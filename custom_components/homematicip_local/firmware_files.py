"""
WebSocket commands for the device firmware files a CCU stores.

The panel lists, uploads and deletes the files, reads their changelogs, and has
newer ones fetched from eQ-3. Everything goes through
``control.central.device_firmware``, which openccu-loom-client provides for a
loom entry. A central without it, or one that reports ``is_supported`` as
false, offers none of it: the commands answer ``not_supported`` and
``get_user_permissions`` tells the panel to leave the page out.

An upload reaches Home Assistant through its own ``file_upload`` view first;
the command names the id that view returned.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from functools import wraps
import logging
from typing import TYPE_CHECKING, Any, Final

import probatio as vol

from aiohomematic.exceptions import BaseHomematicException
from homeassistant.components.file_upload import process_uploaded_file
from homeassistant.components.websocket_api import async_register_command
from homeassistant.components.websocket_api.connection import ActiveConnection
from homeassistant.components.websocket_api.decorators import async_response, websocket_command
from homeassistant.core import HomeAssistant, callback

from .const import DOMAIN
from .firmware_notice import async_check_new_firmware
from .permissions import SCOPE_SYSTEM_ADMIN, require_scope
from .support import LOOM_ADMIN_ROLE_HINT, loom_forbidden_error

if TYPE_CHECKING:
    from .control_unit import ControlUnit

_LOGGER = logging.getLogger(__name__)

_FILE_FIELDS: Final = ("id", "name", "version", "min_system_version")
_OFFER_FIELDS: Final = ("name", "version", "installed_version", "device_count", "stored")


@callback
def async_register_firmware_file_commands(hass: HomeAssistant) -> None:
    """Register the commands."""
    async_register_command(hass, ws_list_firmware_files)
    async_register_command(hass, ws_get_firmware_changelog)
    async_register_command(hass, ws_upload_firmware_file)
    async_register_command(hass, ws_delete_firmware_file)
    async_register_command(hass, ws_list_firmware_offers)
    async_register_command(hass, ws_download_firmware_offer)


def supports_firmware_files(*, control: ControlUnit) -> bool:
    """Return whether the entry's CCU stores device firmware files this integration can manage."""
    return _device_firmware(control=control) is not None


def _device_firmware(*, control: ControlUnit) -> Any | None:
    """Return the central's ``device_firmware`` when it is offered; aiohomematic's central has none."""
    device_firmware = getattr(control.central, "device_firmware", None)
    if device_firmware is None or device_firmware.is_supported is not True:
        return None
    return device_firmware


def _firmware_command(
    func: Callable[[HomeAssistant, Any, dict[str, Any]], Awaitable[dict[str, Any]]],
) -> Callable[[HomeAssistant, ActiveConnection, dict[str, Any]], Awaitable[None]]:
    """
    Hand the entry's ``device_firmware`` to a command and send what it returns.

    A refusal that names its reason keeps it as the error code, which the panel
    translates.
    """

    @wraps(func)
    async def wrapper(hass: HomeAssistant, connection: ActiveConnection, msg: dict[str, Any]) -> None:
        entry = hass.config_entries.async_get_entry(msg["entry_id"])
        control: ControlUnit | None = getattr(entry, "runtime_data", None)
        if entry is None or control is None:
            connection.send_error(msg["id"], "not_found", "Config entry not found")
            return
        if (device_firmware := _device_firmware(control=control)) is None:
            connection.send_error(msg["id"], "not_supported", "This system does not manage device firmware files")
            return
        try:
            result = await func(hass, device_firmware, msg)
        except loom_forbidden_error():
            connection.send_error(msg["id"], "forbidden", f"device firmware: {LOOM_ADMIN_ROLE_HINT}")
        except BaseHomematicException as err:
            _LOGGER.debug("Device firmware command %s failed: %s", msg["type"], err)
            reason = str(getattr(err, "reason", None) or "firmware_failed")
            if (min_system_version := getattr(err, "min_system_version", None)) is None:
                connection.send_error(msg["id"], reason, str(err))
                return
            connection.send_error(
                msg["id"],
                reason,
                str(err),
                translation_key="firmware_needs_newer_system",
                translation_domain=DOMAIN,
                translation_placeholders={"min_system_version": min_system_version},
            )
        else:
            connection.send_result(msg["id"], result)
            if "refresh_failed" in result:
                # The files changed: a stored one is no longer new.
                await async_check_new_firmware(hass=hass, entry=entry)

    return wrapper


def _fields(source: Any, *, names: tuple[str, ...]) -> dict[str, Any]:
    return {name: getattr(source, name) for name in names}


def _change(change: Any, /) -> dict[str, Any]:
    return {
        "file": _fields(change.file, names=_FILE_FIELDS),
        "refresh_failed": [str(interface) for interface in change.refresh_failed],
    }


@require_scope(SCOPE_SYSTEM_ADMIN)
@websocket_command(
    {
        vol.Required("type"): "homematicip_local/ccu/list_firmware_files",
        vol.Required("entry_id"): str,
    }
)
@async_response
@_firmware_command
async def ws_list_firmware_files(_hass: HomeAssistant, device_firmware: Any, _msg: dict[str, Any]) -> dict[str, Any]:
    """Return the files stored on the CCU."""
    return {"files": [_fields(file, names=_FILE_FIELDS) for file in await device_firmware.get_files()]}


@require_scope(SCOPE_SYSTEM_ADMIN)
@websocket_command(
    {
        vol.Required("type"): "homematicip_local/ccu/get_firmware_changelog",
        vol.Required("entry_id"): str,
        vol.Required("file_id"): str,
    }
)
@async_response
@_firmware_command
async def ws_get_firmware_changelog(_hass: HomeAssistant, device_firmware: Any, msg: dict[str, Any]) -> dict[str, Any]:
    """Return a stored file's changelog, empty when it has none."""
    return {"text": await device_firmware.get_changelog(file_id=msg["file_id"])}


@require_scope(SCOPE_SYSTEM_ADMIN)
@websocket_command(
    {
        vol.Required("type"): "homematicip_local/ccu/upload_firmware_file",
        vol.Required("entry_id"): str,
        vol.Required("upload_id"): str,
    }
)
@async_response
@_firmware_command
async def ws_upload_firmware_file(hass: HomeAssistant, device_firmware: Any, msg: dict[str, Any]) -> dict[str, Any]:
    """Store a file that was sent to Home Assistant's file_upload view."""

    def _take_upload() -> tuple[str, bytes]:
        with process_uploaded_file(hass, msg["upload_id"]) as path:
            return path.name, path.read_bytes()

    try:
        filename, content = await hass.async_add_executor_job(_take_upload)
    except ValueError as err:
        raise BaseHomematicException("UploadNotFound", str(err)) from err
    return _change(await device_firmware.upload_file(filename=filename, content=content))


@require_scope(SCOPE_SYSTEM_ADMIN)
@websocket_command(
    {
        vol.Required("type"): "homematicip_local/ccu/delete_firmware_file",
        vol.Required("entry_id"): str,
        vol.Required("file_id"): str,
    }
)
@async_response
@_firmware_command
async def ws_delete_firmware_file(_hass: HomeAssistant, device_firmware: Any, msg: dict[str, Any]) -> dict[str, Any]:
    """Remove a stored file."""
    return _change(await device_firmware.delete_file(file_id=msg["file_id"]))


@require_scope(SCOPE_SYSTEM_ADMIN)
@websocket_command(
    {
        vol.Required("type"): "homematicip_local/ccu/list_firmware_offers",
        vol.Required("entry_id"): str,
    }
)
@async_response
@_firmware_command
async def ws_list_firmware_offers(_hass: HomeAssistant, device_firmware: Any, _msg: dict[str, Any]) -> dict[str, Any]:
    """Return newer firmware from eQ-3, whose server is asked for every call."""
    return {"offers": [_fields(offer, names=_OFFER_FIELDS) for offer in await device_firmware.get_offers()]}


@require_scope(SCOPE_SYSTEM_ADMIN)
@websocket_command(
    {
        vol.Required("type"): "homematicip_local/ccu/download_firmware_offer",
        vol.Required("entry_id"): str,
        vol.Required("name"): str,
    }
)
@async_response
@_firmware_command
async def ws_download_firmware_offer(_hass: HomeAssistant, device_firmware: Any, msg: dict[str, Any]) -> dict[str, Any]:
    """Fetch an offer from eQ-3 and store it on the CCU."""
    return _change(await device_firmware.download_offer(name=msg["name"]))
