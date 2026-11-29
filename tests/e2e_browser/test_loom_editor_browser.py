"""In a real browser, the panel hosts the daemon's device editor on a loom entry and saves MASTER.

This is the acceptance of SukramJ/homematicip_local#1377 that the WebSocket
leg (tests/e2e/test_loom_editor_relay.py) cannot give: Home Assistant's own
frontend loads this integration's panel, the panel loads the daemon's
``<loom-device-editor>`` module from Home Assistant's origin, and an edit made
through the editor's own controls travels panel -> relay -> daemon -> godevccu.

Playwright's async API: the Home Assistant test plugin runs an event loop
around every test, which the sync API refuses to share.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
from pathlib import Path
import re
import time
from typing import Any
import urllib.request
import xmlrpc.client

from playwright.async_api import Page, async_playwright, expect
import pytest

from .hass_process import HassInstance

from tests.e2e.stack import DAEMON_TOKEN, BackendStack

pytestmark = pytest.mark.e2e_browser

# HmIP-BSM of godevccu-e2e's fixed device set, channel-1 MASTER as in the
# WebSocket leg (tests/e2e/test_loom_editor_relay.py). The parameter differs:
# the editor folds REPEATED_LONG_PRESS_TIMEOUT_VALUE with its _UNIT into one
# duration control (time-pairs.ts in openccu-loom), while LONG_PRESS_TIME
# (FLOAT 0..25.5 s, read + write in godevccu's HmIP-BSM paramset description)
# is a plain number field.
BSM = "VCU2128127"
MASTER_CHANNEL_NO = 1
MASTER_CHANNEL = f"{BSM}:{MASTER_CHANNEL_NO}"
MASTER_PARAM = "LONG_PRESS_TIME"
# FLOAT read-back from godevccu; one decimal step of the field is far wider.
_VALUE_TOLERANCE = 0.01

_UI_TIMEOUT_MS = 60_000
_SAVED_TOAST = "Parameters saved."
_CCU_TIMEOUT = 30.0


def _daemon_get(backend: BackendStack, path: str) -> Any:
    req = urllib.request.Request(
        f"{backend.daemon_url}/api/v1{path}", headers={"Authorization": f"Bearer {DAEMON_TOKEN}"}
    )
    with urllib.request.urlopen(req, timeout=30.0) as resp:
        return json.loads(resp.read())


def _parameter_label(backend: BackendStack) -> str:
    """Return the label the editor shows for the parameter, as the daemon publishes it.

    The editor renders ``label`` from the channel's ui-schema (ParameterField
    in openccu-loom), so the test reads it from the same answer instead of
    carrying a copy that would drift with the daemon's catalogue.
    """
    schema = _daemon_get(backend, f"/devices/{BSM}/channels/{MASTER_CHANNEL_NO}/ui-schema?paramset=MASTER&locale=en")
    for parameter in schema["parameters"]:
        if parameter["name"] == MASTER_PARAM:
            return str(parameter["label"])
    raise AssertionError(f"{MASTER_PARAM} missing from the ui-schema of {MASTER_CHANNEL}")


def _ccu_value(backend: BackendStack) -> float:
    """Read the parameter from godevccu itself, below the daemon and its caches."""
    with xmlrpc.client.ServerProxy(f"http://127.0.0.1:{backend.ccu_xml_rpc_port}") as proxy:
        paramset = proxy.getParamset(MASTER_CHANNEL, "MASTER")
    assert isinstance(paramset, dict)
    return float(paramset[MASTER_PARAM])


def _wait_for_ccu_value(backend: BackendStack, expected: float) -> None:
    deadline = time.monotonic() + _CCU_TIMEOUT
    value = _ccu_value(backend)
    while abs(value - expected) > _VALUE_TOLERANCE and time.monotonic() < deadline:
        time.sleep(0.25)
        value = _ccu_value(backend)
    assert abs(value - expected) <= _VALUE_TOLERANCE, f"godevccu holds {MASTER_PARAM}={value}, expected {expected}"


def _label_pattern(field_label: str) -> re.Pattern[str]:
    """Match the parameter's label element.

    The label's element also carries the unit in a nested element
    (ParameterField in openccu-loom: ``Minimum duration ... press`` + ``s``),
    so an exact text match never hits; the label is anchored at the start.
    """
    return re.compile(rf"^{re.escape(field_label)}(\s|$)")


async def _save_through_editor(page: Page, field_label: str, value: float) -> None:
    """Edit the field with the editor's own controls and confirm the write preview."""
    # A success toast stays for 4 s (toast.svelte.ts in openccu-loom); wait
    # out the previous save's, so the one seen below belongs to this save.
    saved = page.get_by_text(_SAVED_TOAST, exact=True)
    await expect(saved).to_have_count(0, timeout=_UI_TIMEOUT_MS)
    channel = page.locator(f'section[data-channel="{MASTER_CHANNEL_NO}"]')
    # A parameter row is the innermost grid holding the label; its number
    # input is the field's editor (ParameterField in openccu-loom).
    row = channel.locator("div.grid").filter(has=page.get_by_text(_label_pattern(field_label))).last
    field = row.locator('input[type="number"]')
    await expect(field).to_be_enabled(timeout=_UI_TIMEOUT_MS)
    await field.fill(str(value))
    apply = page.get_by_role("button", name="Apply", exact=True)
    await expect(apply).to_be_enabled()
    await apply.click()
    dialog = page.get_by_role("dialog", name="Review this write")
    await expect(dialog).to_be_visible()
    await dialog.get_by_role("button", name="Write", exact=True).click()
    await expect(saved.first).to_be_visible(timeout=_UI_TIMEOUT_MS)


async def _open_editor(page: Page, hass: HassInstance, field_label: str) -> None:
    """Open the device from the panel's own list; on loom it opens the daemon's editor."""
    await page.goto(f"{hass.url}/homematic-config")
    # The panel's device list (Lit, served by list_devices on loom).
    await page.get_by_text(BSM).first.click(timeout=_UI_TIMEOUT_MS)
    await expect(page.locator("loom-device-editor")).to_be_attached(timeout=_UI_TIMEOUT_MS)
    # Channel blocks start collapsed; the header button opens one
    # (DeviceParameters in openccu-loom: aria-expanded on the block's toggle).
    channel = page.locator(f'section[data-channel="{MASTER_CHANNEL_NO}"]')
    toggle = channel.locator("button[aria-expanded]").first
    await expect(toggle).to_be_visible(timeout=_UI_TIMEOUT_MS)
    if await toggle.get_attribute("aria-expanded") != "true":
        await toggle.click()
    label = channel.get_by_text(_label_pattern(field_label))
    await expect(label).to_be_visible(timeout=_UI_TIMEOUT_MS)


async def test_panel_hosts_the_editor_and_saves_master(hass_instance: HassInstance, backend: BackendStack) -> None:
    """Open the device from the panel, save MASTER through the editor, find the value on godevccu."""
    field_label = await asyncio.to_thread(_parameter_label, backend)
    original = await asyncio.to_thread(_ccu_value, backend)
    original = round(original, 1)
    target = 1.5 if abs(original - 1.5) > _VALUE_TOLERANCE else 2.0
    artefacts = Path(os.environ.get("E2E_BROWSER_WORKDIR", "")) if os.environ.get("E2E_BROWSER_WORKDIR") else None

    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        context = await browser.new_context(locale="en-US", viewport={"width": 1400, "height": 1000})
        await context.tracing.start(screenshots=True, snapshots=True)
        # The frontend restores a session from localStorage.hassTokens; set it
        # before the first document of the origin runs.
        tokens = json.dumps(hass_instance.browser_tokens())
        await context.add_init_script(
            f"if (location.origin === {json.dumps(hass_instance.url)}) "
            f"window.localStorage.setItem('hassTokens', JSON.stringify({tokens}));"
        )
        page = await context.new_page()
        page_errors: list[str] = []
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        # A rejected callWS surfaces as a bare "Object" page error; the
        # failed results on Home Assistant's socket name the command.
        sent: dict[int, str] = {}
        failed_ws: list[str] = []

        def _on_socket(ws: Any) -> None:
            def _messages(payload: str | bytes) -> list[dict[str, Any]]:
                with contextlib.suppress(ValueError, TypeError):
                    decoded = json.loads(payload)
                    return [m for m in (decoded if isinstance(decoded, list) else [decoded]) if isinstance(m, dict)]
                return []

            def _sent(payload: str | bytes) -> None:
                for msg in _messages(payload):
                    if "id" in msg:
                        sent[msg["id"]] = str(msg.get("type", "?"))

            def _received(payload: str | bytes) -> None:
                for msg in _messages(payload):
                    if msg.get("type") == "result" and not msg.get("success"):
                        failed_ws.append(f"{sent.get(msg.get('id', -1), '?')}: {msg.get('error')}")

            ws.on("framesent", _sent)
            ws.on("framereceived", _received)

        page.on("websocket", _on_socket)
        passed = False
        try:
            await _open_editor(page, hass_instance, field_label)
            saved = False
            try:
                await _save_through_editor(page, field_label, target)
                saved = True
                await asyncio.to_thread(_wait_for_ccu_value, backend, target)
            finally:
                # Leave godevccu as found, through the same path the edit took.
                if saved:
                    await _save_through_editor(page, field_label, original)
                    await asyncio.to_thread(_wait_for_ccu_value, backend, original)
            assert page_errors == [], f"page errors {page_errors}; failed WebSocket results {failed_ws}"
            passed = True
        finally:
            if artefacts is not None and not passed:
                # Best effort: a failed capture must not hide the test's own error.
                with contextlib.suppress(Exception):
                    await page.screenshot(path=str(artefacts / "failure.png"))
                with contextlib.suppress(Exception):
                    channel = page.locator(f'section[data-channel="{MASTER_CHANNEL_NO}"]')
                    await channel.screenshot(path=str(artefacts / "failure-channel.png"))
                    (artefacts / "failure-channel.txt").write_text(await channel.inner_text(), encoding="utf-8")
                await context.tracing.stop(path=str(artefacts / "trace.zip"))
            else:
                await context.tracing.stop()
            await browser.close()
