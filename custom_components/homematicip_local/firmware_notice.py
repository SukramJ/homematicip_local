"""
A repair issue for newer device firmware at eQ-3.

openccu-loom can ask eQ-3 once a day for firmware newer than what the devices
of a CCU run; the operator switches that on in the daemon. This module reads
the answer through ``central.device_firmware`` and keeps one issue per entry
equal to it. It never contacts eQ-3, neither itself nor through the daemon.
"""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import TYPE_CHECKING, Final

from aiohomematic.exceptions import BaseHomematicException
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.event import async_track_time_interval

from .const import (
    CONF_ADVANCED_CONFIG,
    CONF_ENABLE_SYSTEM_NOTIFICATIONS,
    CONF_INSTANCE_NAME,
    DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS,
    DOMAIN,
)
from .control_unit import signal_central_state_changed
from .support import plain_text

if TYPE_CHECKING:
    from .control_unit import ControlUnit

_LOGGER: Final = logging.getLogger(__name__)

_ISSUE_KEY: Final = "new_device_firmware"
_INTERVAL: Final = timedelta(hours=6)


def new_firmware_issue_id(*, entry_id: str) -> str:
    """Return the id of an entry's issue."""
    return f"{entry_id}_{_ISSUE_KEY}"


@callback
def async_follow_new_firmware(*, hass: HomeAssistant, entry: ConfigEntry[ControlUnit]) -> None:
    """Check now, every few hours, and after every state change of the central."""

    @callback
    def check(_now: datetime | None = None) -> None:
        _ = entry.async_create_background_task(
            hass, async_check_new_firmware(hass=hass, entry=entry), name="homematicip_local new firmware check"
        )

    entry.async_on_unload(async_dispatcher_connect(hass, signal_central_state_changed(entry_id=entry.entry_id), check))
    entry.async_on_unload(async_track_time_interval(hass, check, _INTERVAL, cancel_on_shutdown=True))
    check()


async def async_check_new_firmware(*, hass: HomeAssistant, entry: ConfigEntry[ControlUnit]) -> None:
    """
    Make the issue say what the backend knows of now.

    A backend that cannot be asked changes nothing; one that offers no such
    search has nothing to report.
    """
    issue_id = new_firmware_issue_id(entry_id=entry.entry_id)
    firmware: tuple[str, ...] = ()
    device_firmware = getattr(entry.runtime_data.central, "device_firmware", None)
    enabled = entry.data.get(CONF_ADVANCED_CONFIG, {}).get(
        CONF_ENABLE_SYSTEM_NOTIFICATIONS, DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS
    )
    if enabled and device_firmware is not None and device_firmware.is_supported is True:
        try:
            firmware = await device_firmware.get_new_firmware()
        except BaseHomematicException as err:
            _LOGGER.debug("Could not read the new device firmware of %s: %s", entry.title, err)
            return
    listed = "\n".join(f"- {plain_text(text=item)}" for item in firmware)
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    if issue is not None and (issue.translation_placeholders or {}).get("firmware") != listed:
        # An issue the user ignored stays ignored while it exists; other
        # firmware is a new one.
        ir.async_delete_issue(hass=hass, domain=DOMAIN, issue_id=issue_id)
    if not firmware:
        return
    ir.async_create_issue(
        hass=hass,
        domain=DOMAIN,
        config_entry_id=entry.entry_id,
        issue_id=issue_id,
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=_ISSUE_KEY,
        translation_placeholders={
            "instance_name": str(entry.data.get(CONF_INSTANCE_NAME, entry.title)),
            "firmware": listed,
        },
    )
