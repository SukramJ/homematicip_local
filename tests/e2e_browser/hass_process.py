"""A real Home Assistant process for the browser leg.

The pytest Home Assistant harness runs the core inside the test process and
serves no frontend, so the panel cannot be loaded from it. This module starts
``python -m homeassistant`` against a throwaway configuration directory with
this checkout's integration linked in, seeds the loom config entry, completes
onboarding through Home Assistant's public onboarding API and hands back the
tokens a browser needs to open the frontend logged in.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
import concurrent.futures
import contextlib
from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import sys
import time
from typing import Any
import urllib.parse
import urllib.request
import uuid

import aiohttp

from tests.e2e.sign_editor import KEY_ID
from tests.e2e.stack import _Managed, _pick_free_port, _spawn, _wait_for_http_ok

_REPO_ROOT = Path(__file__).resolve().parents[2]
_INTEGRATION_DIR = _REPO_ROOT / "custom_components" / "homematicip_local"

HA_USER_NAME = "E2E Admin"
HA_USERNAME = "e2e-admin"
HA_PASSWORD = "e2e-admin-pw"


@dataclass(slots=True)
class HassInstance:
    """A running Home Assistant process and a logged-in admin's tokens."""

    url: str
    config_dir: Path
    tokens: dict[str, Any]
    entry_id: str

    @property
    def access_token(self) -> str:
        """Return the admin's access token."""
        return str(self.tokens["access_token"])

    def browser_tokens(self) -> dict[str, Any]:
        """Return the object the frontend keeps under ``localStorage.hassTokens``.

        The frontend's token store (``home-assistant-js-websocket`` ``getAuth``
        with ``loadTokens``) restores a session from this shape; ``hassUrl``
        must be the page's origin and ``clientId`` the client the tokens were
        issued to.
        """
        return {
            "hassUrl": self.url,
            "clientId": f"{self.url}/",
            "access_token": self.tokens["access_token"],
            "refresh_token": self.tokens["refresh_token"],
            "token_type": "Bearer",
            "expires_in": self.tokens["expires_in"],
            "expires": int(time.time() * 1000) + int(self.tokens["expires_in"]) * 1000,
        }

    def get_json(self, path: str) -> Any:
        """GET an authenticated Home Assistant REST path and decode the JSON body."""
        req = urllib.request.Request(f"{self.url}{path}", headers={"Authorization": f"Bearer {self.access_token}"})
        with urllib.request.urlopen(req, timeout=10.0) as resp:
            return json.loads(resp.read())


def _post(url: str, *, json_body: Any = None, form: dict[str, str] | None = None, token: str | None = None) -> Any:
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    else:
        data = json.dumps(json_body or {}).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30.0) as resp:
        return json.loads(resp.read() or b"{}")


def _write_config(config_dir: Path, *, port: int, entry: dict[str, Any]) -> None:
    (config_dir / "configuration.yaml").write_text(
        "homeassistant:\n"
        "  name: E2E Browser\n"
        "  time_zone: Europe/Berlin\n"
        "  unit_system: metric\n"
        "http:\n"
        "  server_host: 127.0.0.1\n"
        f"  server_port: {port}\n"
        "frontend:\n"
        "config:\n"
        # The frontend asks recorder/info on every load; without the recorder
        # (part of default_config on a real installation) the rejection is
        # an uncaught page error.
        "recorder:\n"
        "logger:\n"
        "  default: warning\n"
        "  logs:\n"
        "    custom_components.homematicip_local: debug\n"
        "    openccu_loom_client: debug\n",
        encoding="utf-8",
    )
    custom = config_dir / "custom_components"
    custom.mkdir()
    integration = custom / "homematicip_local"
    if public_key := os.environ.get("E2E_EDITOR_PUBLIC_KEY"):
        # The daemon under test is signed for this run (tests/e2e/sign_editor.py).
        # Its key goes into a copy, so the integration itself has no way to add one.
        # Without an __init__.py the package of this checkout would win: Home
        # Assistant runs with the checkout on its import path.
        (custom / "__init__.py").touch()
        shutil.copytree(_INTEGRATION_DIR, integration)
        with (integration / "loom_editor_signature.py").open("a", encoding="utf-8") as module:
            module.write(f"\nEDITOR_PUBLIC_KEYS[{KEY_ID!r}] = {public_key!r}\n")
    else:
        integration.symlink_to(_INTEGRATION_DIR, target_is_directory=True)
    storage = config_dir / ".storage"
    storage.mkdir()
    # Every onboarding step but the user step is done (see _onboard); the
    # store's version is homeassistant.components.onboarding STORAGE_VERSION.
    (storage / "onboarding").write_text(
        json.dumps(
            {
                "version": 4,
                "minor_version": 1,
                "key": "onboarding",
                "data": {"done": ["core_config", "analytics", "integration"]},
            }
        ),
        encoding="utf-8",
    )
    # Seeded at store version 1.1: Home Assistant's own migration
    # (ConfigEntryStore._async_migrate_func) fills every key a later minor
    # version added, so the seed does not track the store's current shape.
    (storage / "core.config_entries").write_text(
        json.dumps({"version": 1, "minor_version": 1, "key": "core.config_entries", "data": {"entries": [entry]}}),
        encoding="utf-8",
    )


def _onboard(url: str) -> dict[str, Any]:
    """Create the owner through the onboarding API and exchange its code for tokens.

    The other onboarding steps are seeded as done (``_write_config``): the
    ``core_config`` step sets up Home Assistant's default integrations
    (conversation, tts, met, ...), whose requirements this environment does
    not carry, and one failing import breaks ``get_services`` for the whole
    frontend.
    """
    client_id = f"{url}/"
    created = _post(
        f"{url}/api/onboarding/users",
        json_body={
            "client_id": client_id,
            "name": HA_USER_NAME,
            "username": HA_USERNAME,
            "password": HA_PASSWORD,
            "language": "en",
        },
    )
    tokens = _post(
        f"{url}/auth/token",
        form={"grant_type": "authorization_code", "code": created["auth_code"], "client_id": client_id},
    )
    return dict(tokens)


def _promote_http_config(url: str, access_token: str) -> None:
    """Keep the HTTP settings this instance started with.

    Home Assistant migrates an ``http:`` YAML block into a pending trial
    configuration, asks the user to confirm it in a dialog over every page and
    reverts to the stored default after a deadline
    (``homeassistant.components.http.config``, ``async_load_config``). The
    ``http/config/promote`` command is the confirmation that dialog sends.
    """

    async def _promote() -> None:
        async with aiohttp.ClientSession() as session, session.ws_connect(f"{url}/api/websocket") as ws:
            assert (await ws.receive_json())["type"] == "auth_required"
            await ws.send_json({"type": "auth", "access_token": access_token})
            assert (await ws.receive_json())["type"] == "auth_ok"
            await ws.send_json({"id": 1, "type": "http/config/promote"})
            reply = await asyncio.wait_for(ws.receive_json(), timeout=30.0)
            assert reply.get("success"), reply

    # Fixtures run beside the test plugin's event loop; a private loop on a
    # worker thread stays clear of it.
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(asyncio.run, _promote()).result(timeout=60.0)


def _wait_for_entry_loaded(hass: HassInstance, *, timeout: float = 120.0) -> None:
    deadline = time.monotonic() + timeout
    state = None
    while time.monotonic() < deadline:
        entries = hass.get_json("/api/config/config_entries/entry")
        state = next((e.get("state") for e in entries if e.get("entry_id") == hass.entry_id), None)
        if state == "loaded":
            return
        if state in {"setup_error", "migration_error", "failed_unload"}:
            break
        time.sleep(0.5)
    raise RuntimeError(f"config entry {hass.entry_id} did not load (state {state!r}); see home-assistant.log")


def _wait_for_hass(managed: _Managed, *, url: str, log_path: Path, timeout: float = 180.0) -> None:
    """Wait for the HTTP server; fail at once, with the log's end, when the process exits."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if (code := managed.proc.poll()) is not None:
            tail = log_path.read_text(encoding="utf-8", errors="replace")[-2000:]
            raise RuntimeError(f"Home Assistant exited with {code} before serving HTTP:\n{tail}")
        with contextlib.suppress(TimeoutError):
            _wait_for_http_ok(f"{url}/api/onboarding", timeout=2.0)
            return
    raise TimeoutError(f"Home Assistant did not serve {url} within {timeout}s; see {log_path}")


@contextlib.contextmanager
def hass_process(workdir: Path, *, entry_data: dict[str, Any], unique_id: str, title: str) -> Iterator[HassInstance]:
    """Run Home Assistant with one seeded config entry and yield a logged-in instance."""
    config_dir = workdir / "hass-config"
    # A kept workdir (E2E_BROWSER_WORKDIR) may hold the previous run's instance.
    shutil.rmtree(config_dir, ignore_errors=True)
    config_dir.mkdir()
    port = _pick_free_port()
    entry_id = uuid.uuid4().hex
    _write_config(
        config_dir,
        port=port,
        entry={
            "entry_id": entry_id,
            "domain": "homematicip_local",
            "title": title,
            "data": entry_data,
            "options": {},
            "source": "user",
            # The version the WebSocket leg's MockConfigEntry carries, so both
            # legs take the integration's same migration path.
            "version": 17,
            "unique_id": unique_id,
            "disabled_by": None,
        },
    )
    managed: _Managed = _spawn(
        "hass",
        [sys.executable, "-m", "homeassistant", "--config", str(config_dir), "--skip-pip"],
        workdir=workdir,
    )
    try:
        url = f"http://127.0.0.1:{port}"
        _wait_for_hass(managed, url=url, log_path=workdir / "hass.log")
        hass = HassInstance(url=url, config_dir=config_dir, tokens=_onboard(url), entry_id=entry_id)
        _promote_http_config(url, hass.access_token)
        _wait_for_entry_loaded(hass)
        yield hass
    finally:
        managed.terminate()
