"""The WebSocket commands for the device firmware files of a CCU."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, Mock

from aiohttp import FormData
from openccu_loom_client.exceptions import LoomForbiddenError, LoomTransportError
import pytest
from pytest_homeassistant.common import MockConfigEntry, MockUser

from aiohomematic.exceptions import BaseHomematicException
from custom_components.homematicip_local.const import BACKEND_LOOM, CONF_ADVANCED_CONFIG, CONF_BACKEND, DOMAIN
from custom_components.homematicip_local.support import LOOM_ADMIN_ROLE_HINT
from custom_components.homematicip_local.websocket_api import async_register_websocket_commands
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

ENTRY_ID = "loom-entry"
FILE = {"id": "321", "name": "HmIP-SWDO-I", "version": "1.18.10", "min_system_version": "3.65.11"}
OFFER = {"name": "HmIP-SAM", "version": "1.4.6", "installed_version": "1.4.0", "device_count": 2, "stored": False}
CHANGE = SimpleNamespace(file=SimpleNamespace(**FILE), refresh_failed=("BidCos-RF",))
CHANGE_RESULT = {"file": FILE, "refresh_failed": ["BidCos-RF"]}

COMMANDS: dict[str, dict[str, Any]] = {
    "list_firmware_files": {},
    "get_firmware_changelog": {"file_id": "321"},
    "upload_firmware_file": {"upload_id": "missing"},
    "delete_firmware_file": {"file_id": "321"},
    "list_firmware_offers": {},
    "download_firmware_offer": {"name": "HmIP-SAM"},
}


class RefusedError(BaseHomematicException):
    """A refusal that names its reason, as the backends raise it."""

    def __init__(self, *, reason: str, min_system_version: str | None = None) -> None:
        """Keep the reason."""
        super().__init__("RefusedError", "refused")
        self.reason = reason
        self.min_system_version = min_system_version


@pytest.fixture
async def device_firmware(hass: HomeAssistant) -> Mock:
    """Add a loom entry and return its ``central.device_firmware``."""
    assert await async_setup_component(hass, "websocket_api", {})
    assert await async_setup_component(hass, "file_upload", {})
    async_register_websocket_commands(hass)
    entry = MockConfigEntry(
        domain=DOMAIN,
        entry_id=ENTRY_ID,
        data={CONF_BACKEND: BACKEND_LOOM, "instance_name": "test", CONF_ADVANCED_CONFIG: {}},
        state=ConfigEntryState.LOADED,
    )
    entry.add_to_hass(hass)
    firmware = Mock(
        is_supported=True,
        get_files=AsyncMock(return_value=(SimpleNamespace(**FILE),)),
        get_changelog=AsyncMock(return_value="Version 1"),
        upload_file=AsyncMock(return_value=CHANGE),
        delete_file=AsyncMock(return_value=CHANGE),
        get_offers=AsyncMock(return_value=(SimpleNamespace(**OFFER),)),
        download_offer=AsyncMock(return_value=CHANGE),
        get_new_firmware=AsyncMock(return_value=()),
    )
    entry.runtime_data = SimpleNamespace(central=SimpleNamespace(model="openccu-loom", device_firmware=firmware))
    return firmware


async def _call(client: Any, command: str, /, **params: Any) -> dict[str, Any]:
    await client.send_json_auto_id({"type": f"homematicip_local/ccu/{command}", "entry_id": ENTRY_ID, **params})
    response: dict[str, Any] = await client.receive_json()
    return response


async def test_results(hass: HomeAssistant, device_firmware: Mock, hass_ws_client: Any) -> None:
    """Every command answers with plain fields and hands its parameter on."""
    client = await hass_ws_client(hass)
    expected = {
        "list_firmware_files": {"files": [FILE]},
        "get_firmware_changelog": {"text": "Version 1"},
        "delete_firmware_file": CHANGE_RESULT,
        "list_firmware_offers": {"offers": [OFFER]},
        "download_firmware_offer": CHANGE_RESULT,
    }
    for command, result in expected.items():
        assert (await _call(client, command, **COMMANDS[command]))["result"] == result
    device_firmware.get_changelog.assert_awaited_once_with(file_id="321")
    device_firmware.delete_file.assert_awaited_once_with(file_id="321")
    device_firmware.download_offer.assert_awaited_once_with(name="HmIP-SAM")


async def test_upload(
    hass: HomeAssistant, device_firmware: Mock, hass_client: Any, hass_ws_client: Any, tmp_path: Path
) -> None:
    """The file sent to Home Assistant's upload view reaches the backend once."""
    http = await hass_client()
    form = FormData()
    form.add_field("file", b"\x1f\x8bdata", filename="HmIP-SWDO-I.tgz")
    response = await http.post("/api/file_upload", data=form)
    assert response.status == 200
    upload_id = (await response.json())["file_id"]

    client = await hass_ws_client(hass)
    assert (await _call(client, "upload_firmware_file", upload_id=upload_id))["result"] == CHANGE_RESULT
    device_firmware.upload_file.assert_awaited_once_with(filename="HmIP-SWDO-I.tgz", content=b"\x1f\x8bdata")

    again = await _call(client, "upload_firmware_file", upload_id=upload_id)
    assert again["error"]["code"] == "firmware_failed"
    device_firmware.upload_file.assert_awaited_once()


async def test_refusals(hass: HomeAssistant, device_firmware: Mock, hass_ws_client: Any) -> None:
    """The reason becomes the error code; a token without admin rights gets the hint."""
    client = await hass_ws_client(hass)
    cases: tuple[tuple[Exception, str], ...] = (
        (RefusedError(reason="needs_newer_system", min_system_version="3.65.11"), "needs_newer_system"),
        (RefusedError(reason="source_unavailable"), "source_unavailable"),
        (LoomTransportError("no connection"), "firmware_failed"),
        (LoomForbiddenError(status=403), "forbidden"),
    )
    for error, code in cases:
        device_firmware.download_offer.side_effect = error
        answer = (await _call(client, "download_firmware_offer", name="HmIP-SAM"))["error"]
        assert answer["code"] == code
        if code == "needs_newer_system":
            assert answer["translation_placeholders"] == {"min_system_version": "3.65.11"}
        if code == "forbidden":
            assert LOOM_ADMIN_ROLE_HINT in answer["message"]


async def test_not_offered(hass: HomeAssistant, device_firmware: Mock, hass_ws_client: Any) -> None:
    """A central that does not offer the files, or knows nothing of them, is not asked."""
    client = await hass_ws_client(hass)
    entry = hass.config_entries.async_get_entry(ENTRY_ID)
    assert entry is not None

    async def offered() -> bool:
        await client.send_json_auto_id({"type": "homematicip_local/config/get_user_permissions", "entry_id": ENTRY_ID})
        result: bool = (await client.receive_json())["result"]["firmware_files"]
        return result

    assert await offered() is True
    device_firmware.is_supported = False
    for central in (entry.runtime_data.central, SimpleNamespace(model="CCU")):
        entry.runtime_data = SimpleNamespace(central=central)
        assert await offered() is False
        for command, params in COMMANDS.items():
            assert (await _call(client, command, **params))["error"]["code"] == "not_supported"
    assert device_firmware.mock_calls == []


async def test_admins_only(
    hass: HomeAssistant, device_firmware: Mock, hass_ws_client: Any, hass_admin_user: MockUser
) -> None:
    """No granted permission stands in for an administrator."""
    hass_admin_user.groups = []
    client = await hass_ws_client(hass)
    for command, params in COMMANDS.items():
        assert (await _call(client, command, **params))["error"]["code"] == "unauthorized"
    assert device_firmware.mock_calls == []
