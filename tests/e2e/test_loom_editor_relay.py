"""End-to-end acceptance of the openccu-loom device editor relay (WebSocket leg).

Home Assistant, this integration, the openccu-loom daemon and godevccu run as
real processes; the test drives the relay the way the panel's
``<loom-device-editor>`` transport does — ``loom/editor/manifest``,
``loom/editor/request`` and ``loom/editor/subscribe`` over Home Assistant's
WebSocket API — and checks what reached the daemon and the simulated CCU.

The daemon must be built with its SPA and editor component embedded
(``npm run build`` in openccu-loom ``assets/ui`` before ``go build``);
without them the manifest answers 404 and every test here fails on
``available``. The component must also be signed for this run
(``tests/e2e/sign_editor.py``). Opt-in: ``pytest -m e2e -n0``.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
import hashlib
import os
from typing import Any

from openccu_loom_client import on_behalf_of_label
import pytest
from pytest_homeassistant.common import MockConfigEntry, MockUser

from custom_components.homematicip_local.const import (
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_INSTANCE_NAME,
    CONF_LOOM_PORT,
    CONF_LOOM_TOKEN,
    CONF_TLS,
    CONF_VERIFY_TLS,
    DOMAIN,
)
from custom_components.homematicip_local.loom_editor_signature import EDITOR_PUBLIC_KEYS
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

from .sign_editor import KEY_ID
from .stack import CCU_DEVICES, CENTRAL_NAME, DAEMON_TOKEN, BackendStack

pytestmark = [
    pytest.mark.e2e,
    # The addresses below are godevccu-e2e's fixed device set; the full set
    # (GODEVCCU_E2E_DEVICES=all) numbers its devices differently, so the
    # relay is accepted in the default-set gate only.
    pytest.mark.skipif(CCU_DEVICES != "", reason="needs godevccu-e2e's fixed device set"),
]

# The serial godevccu reports; the relay resolves the entry's daemon central
# from it (see test_three_way_parity.SERIAL for why it is the reported one).
SERIAL = "DEVCCU0001"

# HmIP-BSM of godevccu-e2e's fixed device set (cmd/godevccu-e2e/main.go).
BSM = "VCU2128127"
# Channel 1 MASTER of HmIP-BSM in godevccu's paramset description
# (internal/embed/data/paramset_descriptions/HmIP-BSM.json): INTEGER 0..63,
# default 2, OPERATIONS 3 (read + write). An integer so the read-back compares
# exactly.
MASTER_CHANNEL = f"{BSM}:1"
MASTER_PARAM = "REPEATED_LONG_PRESS_TIMEOUT_VALUE"
# Channel 4 VALUES STATE: BOOL, OPERATIONS 7 (read + write + event).
EVENT_CHANNEL_NO = 4
EVENT_PARAM = "STATE"

_REPLY_TIMEOUT = 30.0
_FRAME_TIMEOUT = 30.0


class _Ws:
    """Home Assistant WebSocket client speaking the relay's three commands."""

    def __init__(self, client: Any, entry_id: str) -> None:
        self._client = client
        self._entry_id = entry_id
        self._next_id = 0

    async def call(self, **msg: Any) -> dict[str, Any]:
        return await self.result(await self.send(entry_id=self._entry_id, **msg))

    async def manifest(self) -> dict[str, Any]:
        return await self.call(type=f"{DOMAIN}/loom/editor/manifest")

    async def ok(self, method: str, path: str, **kwargs: Any) -> Any:
        """Relay one call that must reach the daemon and answer 2xx; return the body."""
        response = await self.request(method, path, **kwargs)
        assert response["success"], f"{method} {path}: relay error {response.get('error')}"
        status = response["result"]["status"]
        assert 200 <= status < 300, f"{method} {path}: daemon answered {status}: {response['result'].get('body')}"
        return response["result"].get("body")

    async def receive(self) -> dict[str, Any]:
        message: dict[str, Any] = await asyncio.wait_for(self._client.receive_json(), timeout=_REPLY_TIMEOUT)
        return message

    async def request(
        self,
        method: str,
        path: str,
        *,
        query: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
        body: Any = None,
    ) -> dict[str, Any]:
        msg: dict[str, Any] = {
            "type": f"{DOMAIN}/loom/editor/request",
            "method": method,
            "path": path,
            "query": query or {},
            "headers": headers or {},
        }
        if body is not None:
            msg["body"] = body
        return await self.call(**msg)

    async def result(self, msg_id: int) -> dict[str, Any]:
        """Return the result message for ``msg_id``, skipping event messages of open subscriptions."""
        while True:
            message = await self.receive()
            if message.get("id") == msg_id and message.get("type") == "result":
                return message

    async def send(self, **msg: Any) -> int:
        self._next_id += 1
        await self._client.send_json({"id": self._next_id, **msg})
        return self._next_id

    async def subscribe(self) -> int:
        """Open ``loom/editor/subscribe``; return the subscription id once it is acknowledged."""
        sub_id = await self.send(entry_id=self._entry_id, type=f"{DOMAIN}/loom/editor/subscribe")
        subscribed = await self.result(sub_id)
        assert subscribed["success"], subscribed
        return sub_id


@pytest.fixture(autouse=True)
def _editor_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Let the integration know the key the daemon under test was signed with."""
    if public_key := os.environ.get("E2E_EDITOR_PUBLIC_KEY"):
        monkeypatch.setitem(EDITOR_PUBLIC_KEYS, KEY_ID, public_key)


@pytest.fixture
async def ws(hass: HomeAssistant, hass_ws_client: Any, backend: BackendStack) -> AsyncIterator[_Ws]:
    """Set up a loom entry against the shared daemon and hand out an admin WebSocket client."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_BACKEND: "loom",
            CONF_INSTANCE_NAME: "E2eEditor",
            CONF_HOST: "127.0.0.1",
            CONF_LOOM_PORT: backend.daemon_rest_port,
            CONF_LOOM_TOKEN: DAEMON_TOKEN,
            CONF_TLS: False,
            CONF_VERIFY_TLS: False,
            CONF_ADVANCED_CONFIG: {},
        },
        version=17,
        unique_id=SERIAL,
        title="E2eEditor",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id), "loom entry setup failed"
    await hass.async_block_till_done()
    try:
        yield _Ws(await hass_ws_client(hass), entry.entry_id)
    finally:
        await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()


async def test_manifest_serves_the_daemon_module(hass: HomeAssistant, ws: _Ws, hass_client_no_auth: Any) -> None:
    """The manifest names a module URL on Home Assistant's origin that serves the daemon's bundle."""
    response = await ws.manifest()
    assert response["success"], response
    result = response["result"]
    assert result["available"] is True, "daemon built without the editor component (SPA not embedded?)"
    module_url: str = result["module_url"]
    module_hash = module_url.rsplit("/", 1)[-1].removesuffix(".js")

    client = await hass_client_no_auth()
    module = await client.get(module_url)
    assert module.status == 200
    assert module.headers["Content-Type"].startswith("application/javascript")
    body = await module.read()
    assert hashlib.sha256(body).hexdigest() == module_hash
    assert b"loom-device-editor" in body

    # A hash the manifest never named is not fetched from the daemon.
    stale = await client.get(module_url.replace(module_hash, "0" * 64))
    assert stale.status == 404


async def test_a_key_the_integration_does_not_know_offers_no_editor(ws: _Ws, monkeypatch: pytest.MonkeyPatch) -> None:
    """Only the keys the integration carries count, whatever the daemon is signed with."""
    monkeypatch.delitem(EDITOR_PUBLIC_KEYS, KEY_ID, raising=False)
    response = await ws.manifest()
    assert response["success"], response
    assert response["result"]["available"] is False
    refused = await ws.request("GET", "/devices")
    assert refused["error"]["code"] == "editor_unavailable"


async def test_relay_forwards_editor_routes_and_refuses_the_rest(ws: _Ws) -> None:
    """Editor routes reach the daemon; a path outside the manifest or a foreign central does not."""
    devices = await ws.ok("GET", "/devices")
    addresses = {device["address"] for device in devices["items"]}
    assert BSM in addresses, f"godevccu's HmIP-BSM missing from the relayed device list: {sorted(addresses)}"

    # The daemon's own configuration is no editor route (editor-routes.json).
    refused = await ws.request("GET", "/config")
    assert not refused["success"]
    assert refused["error"]["code"] == "route_refused"

    foreign = await ws.request("GET", f"/devices/{BSM}", query={"central": "another-ccu"})
    assert not foreign["success"]
    assert foreign["error"]["code"] == "central_mismatch"

    # The entry's own central passes the check.
    await ws.ok("GET", f"/devices/{BSM}", query={"central": CENTRAL_NAME})


async def test_master_save_end_to_end_records_the_ha_user(ws: _Ws, hass_admin_user: MockUser) -> None:
    """A MASTER paramset saved through the relay lands on the CCU and the change log names the HA user."""
    lock_key = f"channel:{MASTER_CHANNEL}:MASTER"
    master_path = f"/devices/{MASTER_CHANNEL}/paramsets/MASTER"
    # GET /audit is no editor route; the device's change log is, and a
    # paramset write records the device address (not the channel's).
    audit_path = f"/devices/{BSM}/audit"

    before = await ws.ok("GET", master_path)
    original = before[MASTER_PARAM]
    target = 5 if original != 5 else 6
    audit_floor = max((row["id"] for row in await ws.ok("GET", audit_path)), default=0)

    # Without the edit lock the daemon refuses, and the relay hands the 423 to
    # the editor instead of failing the call.
    locked = await ws.request("PUT", master_path, body={MASTER_PARAM: target})
    assert locked["success"], locked
    assert locked["result"]["status"] == 423

    session = await ws.ok("POST", "/sessions/edit", body={"key": lock_key})
    token = session["token"]
    try:
        await ws.ok("PUT", master_path, headers={"X-Edit-Token": token}, body={MASTER_PARAM: target})
        after = await ws.ok("GET", master_path)
        assert after[MASTER_PARAM] == target

        rows = [row for row in await ws.ok("GET", audit_path) if row["id"] > audit_floor]
        assert rows, "the MASTER save left no change-log row"
        expected = on_behalf_of_label(name=hass_admin_user.name or "", user_id=f"ha:{hass_admin_user.id}")
        assert {row.get("on_behalf_of") for row in rows} == {expected}, rows
        assert all(row.get("user") for row in rows), rows
    finally:
        # Leave the shared godevccu as found for the other e2e tests.
        await ws.ok("PUT", master_path, headers={"X-Edit-Token": token}, body={MASTER_PARAM: original})
        await ws.ok("DELETE", "/sessions/edit", body={"key": lock_key, "token": token})


async def test_subscribe_relays_frames_of_the_entry_central(ws: _Ws, backend: BackendStack) -> None:
    """A CCU-side value change reaches the subscriber as the daemon's frame for the entry's central."""
    sub_id = await ws.subscribe()

    state = await ws.ok("GET", f"/devices/{BSM}:{EVENT_CHANNEL_NO}/paramsets/VALUES")
    original = bool(state[EVENT_PARAM])
    await asyncio.to_thread(
        backend.set_ccu_value, address=f"{BSM}:{EVENT_CHANNEL_NO}", value_key=EVENT_PARAM, value=not original
    )
    try:
        frame = await asyncio.wait_for(_value_frame(ws, sub_id), timeout=_FRAME_TIMEOUT)
        payload = frame["payload"]
        assert payload["central"] == CENTRAL_NAME
        assert payload["value"] is (not original)
    finally:
        await asyncio.to_thread(
            backend.set_ccu_value, address=f"{BSM}:{EVENT_CHANNEL_NO}", value_key=EVENT_PARAM, value=original
        )
        unsubscribed = await ws.result(await ws.send(type="unsubscribe_events", subscription=sub_id))
        assert unsubscribed["success"], unsubscribed


async def _value_frame(ws: _Ws, sub_id: int) -> dict[str, Any]:
    """Return the first relayed ``datapoint.value_changed`` frame for the probed data point."""
    while True:
        message = await ws.receive()
        if message.get("id") != sub_id or message.get("type") != "event":
            continue
        frame = message["event"]
        payload = frame.get("payload") if isinstance(frame, dict) else None
        if (
            frame.get("type") == "datapoint.value_changed"
            and isinstance(payload, dict)
            and payload.get("device_address") == BSM
            and payload.get("channel") == EVENT_CHANNEL_NO
            and payload.get("parameter") == EVENT_PARAM
        ):
            return frame
