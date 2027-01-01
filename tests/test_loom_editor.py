"""Test the relay of openccu-loom's device editor component."""

from __future__ import annotations

import asyncio
import base64
import hashlib
from typing import Any
import unicodedata
from unittest.mock import Mock

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from openccu_loom_client import (
    EditorRelayResponse,
    LoomEditorCentralUnresolvedError,
    LoomEditorRouteRefusedError,
    LoomTransportError,
    route_allowed,
)
from openccu_loom_client.wire.rest import EditorComponentManifest, EditorRoute
import pytest
from pytest_homeassistant.common import MockConfigEntry, MockUser

from custom_components.homematicip_local import _any_entry_has_panel_enabled
from custom_components.homematicip_local.const import (
    BACKEND_CCU,
    BACKEND_LOOM,
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_DISABLE_CONFIG_PANEL,
    DOMAIN,
)
from custom_components.homematicip_local.control_unit import signal_central_state_changed
from custom_components.homematicip_local.loom_editor import (
    LOOM_EDITORS_KEY,
    async_register_loom_editor_view,
    async_resume_loom_editor,
    module_url,
)
from custom_components.homematicip_local.loom_editor_signature import EDITOR_PUBLIC_KEYS
from custom_components.homematicip_local.websocket_api import async_register_websocket_commands
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.setup import async_setup_component

ENTRY_ID = "loom-entry"
SERIAL = "3014F711A0001F5A49A0B3C2"
CENTRAL = "ccu-living"
MODULE = b"customElements.define('loom-device-editor', class extends HTMLElement {});\n"
MODULE_HASH = hashlib.sha256(MODULE).hexdigest()

# A slice of the daemon's editor route list (openccu-loom
# assets/ui/src/component/editor-routes.json): method + prefix.
ROUTES = (
    ("GET", "/devices"),
    ("PUT", "/devices/*/paramsets"),
    ("POST", "/devices/*/paramsets"),
    ("POST", "/sessions/edit"),
)

_TEST_KEY = Ed25519PrivateKey.generate()
_TEST_KEY_ID = "tests"


@pytest.fixture(autouse=True)
def _known_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Let the integration know the key these tests sign with."""
    public_key = base64.b64encode(_TEST_KEY.public_key().public_bytes_raw()).decode()
    monkeypatch.setitem(EDITOR_PUBLIC_KEYS, _TEST_KEY_ID, public_key)


class SignedManifest(EditorComponentManifest):
    """The manifest of a daemon that signs its editor (REST API 21.29.0)."""

    signature: str | None = None
    signature_key_id: str | None = None


def _signed_manifest(*, module: bytes) -> SignedManifest:
    """Return the manifest of a release that carries ``module``."""
    module_hash = hashlib.sha256(module).hexdigest()
    signature = _TEST_KEY.sign(b"openccu-loom-editor-v1\n" + module_hash.encode())
    return SignedManifest(
        module_url=f"/app/component/editor-{module_hash}.js",
        hash=module_hash,
        routes=[EditorRoute(method=method, prefix=prefix) for method, prefix in ROUTES],
        signature=base64.b64encode(signature).decode(),
        signature_key_id=_TEST_KEY_ID,
    )


class FakeStream:
    """Stand in for ``EditorFrameStream``: records its lifecycle, lets a test push frames."""

    def __init__(self, *, central: str, on_frame: Any, on_rejected: Any) -> None:
        """Hold what ``open_stream`` was given."""
        self.central = central
        self.on_frame = on_frame
        self.on_rejected = on_rejected
        self.stopped = False

    def push(self, frame: dict[str, Any]) -> None:
        """Deliver one daemon frame, as the client's read loop does."""
        assert not self.stopped
        self.on_frame(frame)

    async def stop(self) -> None:
        """Close the stream."""
        self.stopped = True


class FakeEditor:
    """
    Stand in for ``control.central.editor`` of openccu-loom-client.

    The route check is the client's own ``route_allowed``; only the daemon
    I/O is faked, and every call that would have reached the daemon is
    recorded.
    """

    def __init__(self) -> None:
        """Answer with a manifest, one central and a 200 by default."""
        self.manifest_value: EditorComponentManifest | None = _signed_manifest(module=MODULE)
        self.centrals: dict[str, str] = {SERIAL: CENTRAL}
        self.response = EditorRelayResponse(status=200, body={"ok": True})
        self.relay_error: Exception | None = None
        self.module_bytes = MODULE
        self.manifest_reads = 0
        self.resolve_calls: list[str] = []
        self.sent: list[dict[str, Any]] = []
        self.module_fetches: list[str] = []
        self.streams: list[FakeStream] = []
        self.stream_error: Exception | None = None

    @property
    def open_streams(self) -> list[FakeStream]:
        """Return the streams not stopped yet."""
        return [stream for stream in self.streams if not stream.stopped]

    async def fetch_module(self, *, module_url: str) -> bytes:
        """Return the module bytes."""
        self.module_fetches.append(module_url)
        return self.module_bytes

    async def manifest(self) -> EditorComponentManifest | None:
        """Return the manifest, ``None`` standing for the daemon's 404."""
        self.manifest_reads += 1
        return self.manifest_value

    async def open_stream(self, *, central: str, on_frame: Any, on_rejected: Any = None) -> FakeStream:
        """Open a fake stream, refusing an empty central like the client does."""
        if not central:
            raise LoomEditorCentralUnresolvedError("no central")
        if self.stream_error is not None:
            raise self.stream_error
        stream = FakeStream(central=central, on_frame=on_frame, on_rejected=on_rejected)
        self.streams.append(stream)
        return stream

    async def relay(
        self,
        *,
        routes: list[EditorRoute],
        method: str,
        path: str,
        query: dict[str, str] | None,
        headers: dict[str, str] | None,
        body: Any,
        central: str,
        on_behalf_of: str | None,
    ) -> EditorRelayResponse:
        """Refuse an uncovered call like the client does, else record it."""
        if not central:
            raise LoomEditorCentralUnresolvedError("no central")
        if not route_allowed(routes=routes, method=method, path=path):
            raise LoomEditorRouteRefusedError(f"{method} {path}")
        if self.relay_error is not None:
            raise self.relay_error
        self.sent.append(
            {
                "method": method,
                "path": path,
                "query": {**(query or {}), "central": central},
                "headers": dict(headers or {}),
                "body": body,
                "on_behalf_of": on_behalf_of,
            }
        )
        return self.response

    async def resolve_central(self, *, serial: str) -> str:
        """Name the central of ``serial``."""
        self.resolve_calls.append(serial)
        if not serial or serial not in self.centrals:
            raise LoomEditorCentralUnresolvedError(f"no central for {serial!r}")
        return self.centrals[serial]


def _add_entry(
    hass: HomeAssistant, *, backend: str = BACKEND_LOOM, serial: str | None = SERIAL, entry_id: str = ENTRY_ID
) -> tuple[MockConfigEntry, FakeEditor]:
    """Add a loaded-looking entry whose control unit carries a fake editor."""
    editor = FakeEditor()
    control = Mock()
    control.central.editor = editor
    entry = MockConfigEntry(
        domain=DOMAIN,
        entry_id=entry_id,
        unique_id=serial,
        data={CONF_BACKEND: backend, "instance_name": "loom", CONF_ADVANCED_CONFIG: {}},
        state=ConfigEntryState.LOADED,
    )
    entry.add_to_hass(hass)
    entry.runtime_data = control
    return entry, editor


@pytest.fixture
def register_commands(hass: HomeAssistant) -> None:
    """Register the integration's WebSocket commands."""
    async_register_websocket_commands(hass)


async def _call(client: Any, **msg: Any) -> dict[str, Any]:
    """Send one command and return its response."""
    _call.counter += 1  # type: ignore[attr-defined]
    await client.send_json({"id": _call.counter, **msg})  # type: ignore[attr-defined]
    response: dict[str, Any] = await client.receive_json()
    return response


_call.counter = 0  # type: ignore[attr-defined]


async def _request(client: Any, **fields: Any) -> dict[str, Any]:
    """Send ``loom/editor/request`` for the test entry."""
    msg: dict[str, Any] = {
        "type": "homematicip_local/loom/editor/request",
        "entry_id": ENTRY_ID,
        "method": "GET",
        "path": "/devices/A:1",
    }
    msg.update(fields)
    return await _call(client, **msg)


async def _manifest(client: Any, *, entry_id: str = ENTRY_ID) -> dict[str, Any]:
    """Send ``loom/editor/manifest``."""
    return await _call(client, type="homematicip_local/loom/editor/manifest", entry_id=entry_id)


@pytest.mark.usefixtures("register_commands")
class TestEditorCommands:
    """The two admin-only WebSocket commands."""

    async def test_a_call_naming_another_central_is_refused(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        response = await _request(client, query={"central": "ccu-other"})
        assert response["error"]["code"] == "central_mismatch"
        assert editor.sent == []

    async def test_ccu_entry_is_refused(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass, backend=BACKEND_CCU)
        client = await hass_ws_client(hass)
        for response in (await _manifest(client), await _request(client)):
            assert response["success"] is False
            assert response["error"]["code"] == "not_supported"
        assert editor.manifest_reads == 0
        assert LOOM_EDITORS_KEY not in hass.data

    async def test_central_is_the_one_resolved_by_serial(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        editor.centrals = {"OTHER": "ccu-other", SERIAL: CENTRAL}
        client = await hass_ws_client(hass)
        await _request(client)
        await _request(client, query={"central": CENTRAL})
        assert [sent["query"]["central"] for sent in editor.sent] == [CENTRAL, CENTRAL]
        # Resolved once and cached.
        assert editor.resolve_calls == [SERIAL]

    async def test_daemon_unreachable_is_unavailable(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        editor.relay_error = LoomTransportError("connection refused")
        client = await hass_ws_client(hass)
        response = await _request(client)
        assert response["error"]["code"] == "unavailable"

    async def test_entry_without_serial_is_refused(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass, serial=None)
        client = await hass_ws_client(hass)
        response = await _request(client)
        assert response["error"]["code"] == "central_unresolved"
        assert editor.resolve_calls == [""]
        assert editor.sent == []

    async def test_manifest_404_means_unavailable(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        editor.manifest_value = None
        client = await hass_ws_client(hass)
        response = await _manifest(client)
        assert response["result"] == {"available": False, "module_url": None}
        # The relay refuses as well, and nothing reaches the daemon.
        response = await _request(client)
        assert response["error"]["code"] == "editor_unavailable"
        assert editor.sent == []

    async def test_manifest_available(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _add_entry(hass)
        client = await hass_ws_client(hass)
        response = await _manifest(client)
        assert response["success"] is True
        assert response["result"] == {
            "available": True,
            "module_url": f"/homematicip_local/loom-editor/{ENTRY_ID}/{MODULE_HASH}.js",
        }

    async def test_manifest_without_a_valid_signature_means_unavailable(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_client_no_auth: Any, caplog: pytest.LogCaptureFixture
    ) -> None:
        signed = _signed_manifest(module=MODULE)
        plain = EditorComponentManifest(module_url=signed.module_url, hash=signed.hash, routes=signed.routes)
        other = _signed_manifest(module=b"// another module\n")
        assert await async_setup_component(hass, "http", {})
        _, editor = _add_entry(hass)
        async_register_loom_editor_view(hass=hass)
        client = await hass_ws_client(hass)
        http = await hass_client_no_auth()
        for manifest in (
            plain,
            signed.model_copy(update={"signature": other.signature}),
            signed.model_copy(update={"signature_key_id": "editor-1"}),
        ):
            caplog.clear()
            editor.manifest_value = manifest
            async_dispatcher_send(hass, signal_central_state_changed(entry_id=ENTRY_ID))
            await hass.async_block_till_done()
            assert (await _manifest(client))["result"] == {"available": False, "module_url": None}
            assert (await _request(client))["error"]["code"] == "editor_unavailable"
            assert "0.131.0 or newer" in caplog.text
            assert (await http.get(module_url(entry_id=ENTRY_ID, module_hash=MODULE_HASH))).status == 404
        assert editor.module_fetches == []
        assert editor.sent == []

    async def test_non_admin_is_refused(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_read_only_access_token: str
    ) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass, access_token=hass_read_only_access_token)
        for response in (await _manifest(client), await _request(client)):
            assert response["success"] is False
            assert response["error"]["code"] == "unauthorized"
        assert editor.manifest_reads == 0
        assert editor.sent == []

    @pytest.mark.parametrize("name", ["A" * 200, "Al\x07ex\u200b\n"])
    async def test_on_behalf_of_is_valid_for_any_name(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_admin_user: MockUser, name: str
    ) -> None:
        hass_admin_user.name = name
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        await _request(client)
        label = editor.sent[0]["on_behalf_of"]
        # The daemon's rule (openccu-loom middleware/audit_actor.go, invalidOnBehalfOf).
        assert label
        assert len(label.encode()) <= 128
        assert all(unicodedata.category(ch) not in {"Cc", "Cf"} for ch in label)
        assert label.endswith(f"(ha:{hass_admin_user.id})")

    async def test_on_behalf_of_names_the_ha_user(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_admin_user: MockUser
    ) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        await _request(client, headers={"X-On-Behalf-Of": "Mallory"})
        (sent,) = editor.sent
        assert sent["on_behalf_of"] == f"{hass_admin_user.name} (ha:{hass_admin_user.id})"

    async def test_reconnect_signal_drops_manifest_and_central(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        await _manifest(client)
        await _request(client)
        assert (editor.manifest_reads, len(editor.resolve_calls)) == (1, 1)
        await _manifest(client)
        await _request(client)
        assert (editor.manifest_reads, len(editor.resolve_calls)) == (1, 1)

        # A daemon update while disconnected: new module, central renamed.
        new_module = b"// updated\n"
        new_hash = hashlib.sha256(new_module).hexdigest()
        editor.manifest_value = _signed_manifest(module=new_module)
        editor.centrals[SERIAL] = "ccu-renamed"
        async_dispatcher_send(hass, signal_central_state_changed(entry_id=ENTRY_ID))
        await hass.async_block_till_done()

        response = await _manifest(client)
        assert response["result"]["module_url"].endswith(f"/{new_hash}.js")
        await _request(client)
        assert editor.sent[-1]["query"]["central"] == "ccu-renamed"
        assert (editor.manifest_reads, len(editor.resolve_calls)) == (2, 2)

    @pytest.mark.parametrize(
        ("status", "body"),
        [
            (200, {"address": "A:1"}),
            (204, None),
            (409, {"type": "about:blank", "title": "Conflict", "status": 409}),
            (423, {"title": "Locked", "status": 423}),
        ],
    )
    async def test_request_passes_every_status_through(
        self, hass: HomeAssistant, hass_ws_client: Any, status: int, body: Any
    ) -> None:
        _, editor = _add_entry(hass)
        editor.response = EditorRelayResponse(status=status, body=body)
        client = await hass_ws_client(hass)
        response = await _request(
            client,
            method="PUT",
            path="/devices/A:1/paramsets/MASTER",
            query={"validate": "1"},
            headers={"X-Edit-Token": "tok"},
            body={"LEVEL": 1},
        )
        assert response["success"] is True
        assert response["result"] == {"status": status, "body": body}
        (sent,) = editor.sent
        assert sent["method"] == "PUT"
        assert sent["path"] == "/devices/A:1/paramsets/MASTER"
        assert sent["query"] == {"validate": "1", "central": CENTRAL}
        assert sent["headers"] == {"X-Edit-Token": "tok"}
        assert sent["body"] == {"LEVEL": 1}

    async def test_serial_no_central_reports_is_refused(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        editor.centrals = {"OTHER": "ccu-other"}
        client = await hass_ws_client(hass)
        response = await _request(client)
        assert response["error"]["code"] == "central_unresolved"
        assert editor.sent == []
        # Not cached: once the central reports the serial, the call goes through.
        editor.centrals[SERIAL] = CENTRAL
        response = await _request(client)
        assert response["success"] is True
        assert editor.sent[0]["query"]["central"] == CENTRAL

    @pytest.mark.parametrize(
        ("method", "path"),
        [
            ("POST", "/devices/A:1/release"),
            ("DELETE", "/devices/A:1"),
            ("GET", "/audit"),
            ("PUT", "/devices//paramsets/MASTER"),
        ],
    )
    async def test_uncovered_route_is_refused_and_nothing_sent(
        self, hass: HomeAssistant, hass_ws_client: Any, method: str, path: str
    ) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        response = await _request(client, method=method, path=path)
        assert response["success"] is False
        assert response["error"]["code"] == "route_refused"
        assert editor.sent == []

    async def test_unknown_entry_is_not_found(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        client = await hass_ws_client(hass)
        response = await _manifest(client, entry_id="nope")
        assert response["error"]["code"] == "not_found"


async def _subscribe(client: Any, *, entry_id: str = ENTRY_ID) -> dict[str, Any]:
    """Send ``loom/editor/subscribe``; the response carries its ``id``."""
    return await _call(client, type="homematicip_local/loom/editor/subscribe", entry_id=entry_id)


async def _unsubscribe(client: Any, *, subscription: int) -> dict[str, Any]:
    """End one subscription through Home Assistant's own command."""
    return await _call(client, type="unsubscribe_events", subscription=subscription)


async def _next_event(client: Any) -> dict[str, Any]:
    """Return the next message, failing instead of waiting forever when none comes."""
    message: dict[str, Any] = await asyncio.wait_for(client.receive_json(), timeout=5)
    return message


FRAME = {
    "topic": "device.A.channels.1.data_points.STATE",
    "type": "datapoint.value_changed",
    "seq": 7,
    "payload": {"central": CENTRAL, "device_address": "A", "channel": 1, "parameter": "STATE", "value": True},
}


@pytest.mark.usefixtures("register_commands")
class TestEditorStream:
    """``loom/editor/subscribe``: one daemon stream per entry, relayed frame by frame."""

    async def test_a_refused_credential_drops_the_stream_a_new_subscriber_reopens(
        self, hass: HomeAssistant, hass_ws_client: Any
    ) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        await _subscribe(client)
        (stream,) = editor.streams
        stream.on_rejected()
        await hass.async_block_till_done()
        assert stream.stopped
        second = await hass_ws_client(hass)
        assert (await _subscribe(second))["event"] == {"op": "replay_lost"}
        assert (await _next_event(second))["success"] is True
        assert len(editor.open_streams) == 1
        # The first page missed what happened in between.
        assert (await _next_event(client))["event"] == {"op": "replay_lost"}

    async def test_a_reload_keeps_the_open_editors(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        """The page's subscription outlives the entry's control unit and continues with the next one."""
        entry, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        response = await _subscribe(client)
        hass.data[LOOM_EDITORS_KEY].pop(entry.entry_id).close()
        await hass.async_block_till_done()
        assert editor.open_streams == []

        next_editor = FakeEditor()
        entry.runtime_data = Mock()
        entry.runtime_data.central.editor = next_editor
        async_resume_loom_editor(hass=hass, entry=entry)
        assert (await _next_event(client))["event"] == {"op": "replay_lost"}
        (stream,) = next_editor.open_streams
        stream.push(FRAME)
        assert (await _next_event(client))["event"] == FRAME

        assert (await _unsubscribe(client, subscription=response["id"]))["success"] is True
        await hass.async_block_till_done()
        assert stream.stopped

    async def test_a_renamed_central_reopens_the_stream_and_signals_resync(
        self, hass: HomeAssistant, hass_ws_client: Any
    ) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        response = await _subscribe(client)
        (old,) = editor.streams

        editor.centrals[SERIAL] = "ccu-renamed"
        async_dispatcher_send(hass, signal_central_state_changed(entry_id=ENTRY_ID))
        await hass.async_block_till_done()

        assert old.stopped
        (new,) = editor.open_streams
        assert new.central == "ccu-renamed"
        message = await _next_event(client)
        assert message == {"id": response["id"], "type": "event", "event": {"op": "replay_lost"}}
        new.push(FRAME)
        assert (await _next_event(client))["event"] == FRAME

    async def test_a_state_change_keeps_a_stream_whose_central_is_unchanged(
        self, hass: HomeAssistant, hass_ws_client: Any
    ) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        await _subscribe(client)
        async_dispatcher_send(hass, signal_central_state_changed(entry_id=ENTRY_ID))
        await hass.async_block_till_done()
        (stream,) = editor.streams
        assert not stream.stopped
        # The central was resolved again, not taken from before the change.
        assert len(editor.resolve_calls) == 2

    async def test_an_unload_during_the_subscribe_leaves_no_stream(
        self, hass: HomeAssistant, hass_ws_client: Any
    ) -> None:
        entry, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        waiting, go_on = asyncio.Event(), asyncio.Event()

        async def resolve_central(*, serial: str) -> str:
            waiting.set()
            await go_on.wait()
            return CENTRAL

        editor.resolve_central = resolve_central  # type: ignore[method-assign]
        subscribing = hass.async_create_task(_subscribe(client))
        await waiting.wait()
        hass.data[LOOM_EDITORS_KEY].pop(entry.entry_id).close()
        go_on.set()
        assert (await subscribing)["error"]["code"] == "editor_unavailable"
        assert editor.open_streams == []

    async def test_an_unreachable_daemon_keeps_the_running_stream(
        self, hass: HomeAssistant, hass_ws_client: Any
    ) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        await _subscribe(client)
        editor.centrals.clear()  # resolving fails while the daemon is away
        async_dispatcher_send(hass, signal_central_state_changed(entry_id=ENTRY_ID))
        await hass.async_block_till_done()
        (stream,) = editor.streams
        assert not stream.stopped

    async def test_ccu_entry_and_non_admin_are_refused(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_read_only_access_token: str
    ) -> None:
        _, ccu_editor = _add_entry(hass, backend=BACKEND_CCU, entry_id="ccu-entry")
        client = await hass_ws_client(hass)
        assert (await _subscribe(client, entry_id="ccu-entry"))["error"]["code"] == "not_supported"
        _, editor = _add_entry(hass)
        read_only = await hass_ws_client(hass, access_token=hass_read_only_access_token)
        assert (await _subscribe(read_only))["error"]["code"] == "unauthorized"
        assert ccu_editor.streams == editor.streams == []

    async def test_closing_the_connection_closes_the_stream(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        await _subscribe(client)
        await client.close()
        await hass.async_block_till_done()
        (stream,) = editor.streams
        assert stream.stopped

    async def test_daemon_unreachable_is_unavailable(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        editor.stream_error = LoomTransportError("connection refused")
        client = await hass_ws_client(hass)
        response = await _subscribe(client)
        assert response["error"]["code"] == "unavailable"
        # A later subscribe opens the stream once the daemon is back.
        editor.stream_error = None
        assert (await _subscribe(client))["success"] is True
        assert len(editor.open_streams) == 1

    async def test_frames_reach_the_subscriber_as_sent(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        response = await _subscribe(client)
        assert response["success"] is True
        (stream,) = editor.streams
        assert stream.central == CENTRAL

        stream.push(FRAME)
        stream.push({"op": "replay_lost", "oldest_seq": 3})
        first = await _next_event(client)
        second = await _next_event(client)
        assert first == {"id": response["id"], "type": "event", "event": FRAME}
        assert second["event"] == {"op": "replay_lost", "oldest_seq": 3}

    async def test_subscribers_share_one_stream_the_last_closes_it(
        self, hass: HomeAssistant, hass_ws_client: Any
    ) -> None:
        _, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        first = await _subscribe(client)
        second = await _subscribe(client)
        (stream,) = editor.streams

        stream.push(FRAME)
        received = {(await _next_event(client))["id"], (await _next_event(client))["id"]}
        assert received == {first["id"], second["id"]}

        assert (await _unsubscribe(client, subscription=first["id"]))["success"] is True
        await hass.async_block_till_done()
        assert not stream.stopped
        assert (await _unsubscribe(client, subscription=second["id"]))["success"] is True
        await hass.async_block_till_done()
        assert stream.stopped

    async def test_unloading_the_entry_closes_the_stream(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        entry, editor = _add_entry(hass)
        client = await hass_ws_client(hass)
        await _subscribe(client)
        hass.data[LOOM_EDITORS_KEY][entry.entry_id].close()
        await hass.async_block_till_done()
        (stream,) = editor.streams
        assert stream.stopped

    async def test_unresolved_central_is_refused(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass, serial="UNKNOWN")
        client = await hass_ws_client(hass)
        response = await _subscribe(client)
        assert response["error"]["code"] == "central_unresolved"
        assert editor.streams == []

    async def test_without_a_manifest_no_stream_opens(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        _, editor = _add_entry(hass)
        editor.manifest_value = None
        client = await hass_ws_client(hass)
        response = await _subscribe(client)
        assert response["error"]["code"] == "editor_unavailable"
        assert editor.streams == []


@pytest.mark.usefixtures("register_commands")
class TestEditorModuleView:
    """The module served from Home Assistant's origin."""

    async def test_bytes_not_matching_the_hash_are_502(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_client_no_auth: Any
    ) -> None:
        _, editor = _add_entry(hass)
        editor.module_bytes = b"// tampered\n"
        ws = await hass_ws_client(hass)
        async_register_loom_editor_view(hass=hass)
        url = (await _manifest(ws))["result"]["module_url"]
        http = await hass_client_no_auth()
        resp = await http.get(url)
        assert resp.status == 502

    async def test_ccu_entry_is_404(self, hass: HomeAssistant, hass_ws_client: Any, hass_client_no_auth: Any) -> None:
        _, editor = _add_entry(hass, backend=BACKEND_CCU)
        ws = await hass_ws_client(hass)
        async_register_loom_editor_view(hass=hass)
        await _manifest(ws)
        http = await hass_client_no_auth()
        resp = await http.get(module_url(entry_id=ENTRY_ID, module_hash=MODULE_HASH))
        assert resp.status == 404
        assert editor.manifest_reads == 0
        assert editor.module_fetches == []

    async def test_hash_of_a_previous_connection_is_404(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_client_no_auth: Any
    ) -> None:
        _, editor = _add_entry(hass)
        ws = await hass_ws_client(hass)
        async_register_loom_editor_view(hass=hass)
        url = (await _manifest(ws))["result"]["module_url"]
        async_dispatcher_send(hass, signal_central_state_changed(entry_id=ENTRY_ID))
        await hass.async_block_till_done()
        http = await hass_client_no_auth()
        resp = await http.get(url)
        assert resp.status == 404
        assert editor.manifest_reads == 1

    async def test_serves_the_hash_a_manifest_call_returned(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_client_no_auth: Any
    ) -> None:
        _, editor = _add_entry(hass)
        ws = await hass_ws_client(hass)
        async_register_loom_editor_view(hass=hass)
        url = (await _manifest(ws))["result"]["module_url"]
        http = await hass_client_no_auth()
        for _ in range(2):
            resp = await http.get(url)
            assert resp.status == 200
            assert await resp.read() == MODULE
            assert resp.headers["Content-Type"].startswith("application/javascript")
            assert resp.headers["Cache-Control"] == "public, max-age=31536000, immutable"
        # Fetched once, cached afterwards.
        assert editor.module_fetches == [f"/app/component/editor-{MODULE_HASH}.js"]

    async def test_unauthenticated_request_before_a_manifest_call_is_404(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_client_no_auth: Any
    ) -> None:
        _, editor = _add_entry(hass)
        await hass_ws_client(hass)
        async_register_loom_editor_view(hass=hass)
        http = await hass_client_no_auth()
        resp = await http.get(module_url(entry_id=ENTRY_ID, module_hash=MODULE_HASH))
        assert resp.status == 404
        assert editor.manifest_reads == 0
        assert editor.module_fetches == []

    async def test_wrong_hash_is_404(self, hass: HomeAssistant, hass_ws_client: Any, hass_client_no_auth: Any) -> None:
        _, editor = _add_entry(hass)
        ws = await hass_ws_client(hass)
        async_register_loom_editor_view(hass=hass)
        await _manifest(ws)
        http = await hass_client_no_auth()
        resp = await http.get(module_url(entry_id=ENTRY_ID, module_hash="0" * 64))
        assert resp.status == 404
        assert editor.module_fetches == []


class TestPanelEnablement:
    """A loom entry enables the panel now that it hosts the daemon's editor."""

    async def test_loaded_loom_entry_enables_the_panel(self, hass: HomeAssistant) -> None:
        _add_entry(hass)
        assert _any_entry_has_panel_enabled(hass=hass) is True

    async def test_loom_entry_with_panel_disabled_does_not(self, hass: HomeAssistant) -> None:
        entry, _ = _add_entry(hass)
        hass.config_entries.async_update_entry(
            entry, data={**entry.data, CONF_ADVANCED_CONFIG: {CONF_DISABLE_CONFIG_PANEL: True}}
        )
        assert _any_entry_has_panel_enabled(hass=hass) is False
