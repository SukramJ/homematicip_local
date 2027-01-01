"""The repair issue for newer device firmware at eQ-3."""

from __future__ import annotations

from datetime import timedelta
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, Mock

from freezegun.api import FrozenDateTimeFactory
from openccu_loom_client.exceptions import LoomTransportError
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.homematicip_local.const import (
    BACKEND_LOOM,
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_ENABLE_SYSTEM_NOTIFICATIONS,
    DOMAIN,
)
from custom_components.homematicip_local.firmware_notice import (
    async_check_new_firmware,
    async_follow_new_firmware,
    new_firmware_issue_id,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

ENTRY_ID = "loom-entry"
FOUND = ("HmIP-FSM 1.22.8", "HmIP-SAM 1.4.6")


def _entry(hass: HomeAssistant, /, *, get_new_firmware: Any, **advanced: Any) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        entry_id=ENTRY_ID,
        data={CONF_BACKEND: BACKEND_LOOM, "instance_name": "attic", CONF_ADVANCED_CONFIG: advanced},
    )
    entry.add_to_hass(hass)
    entry.runtime_data = SimpleNamespace(
        central=SimpleNamespace(device_firmware=Mock(is_supported=True, get_new_firmware=get_new_firmware))
    )
    return entry


def _issue(hass: HomeAssistant, /) -> ir.IssueEntry | None:
    return ir.async_get(hass).async_get_issue(DOMAIN, new_firmware_issue_id(entry_id=ENTRY_ID))


async def test_issue_follows_the_backend(hass: HomeAssistant) -> None:
    """The issue names the firmware, survives an unreachable backend, and ends with the firmware."""
    ask = AsyncMock(return_value=FOUND)
    entry = _entry(hass, get_new_firmware=ask)
    await async_check_new_firmware(hass=hass, entry=entry)
    issue = _issue(hass)
    assert issue is not None
    assert issue.config_entry_id == ENTRY_ID
    assert issue.translation_placeholders == {
        "instance_name": "attic",
        "firmware": "- HmIP-FSM 1.22.8\n- HmIP-SAM 1.4.6",
    }

    ask.side_effect = LoomTransportError("offline")
    await async_check_new_firmware(hass=hass, entry=entry)
    assert _issue(hass) is not None

    ask.side_effect = None
    ask.return_value = ()
    await async_check_new_firmware(hass=hass, entry=entry)
    assert _issue(hass) is None


async def test_ignored_issue_returns_for_other_firmware(hass: HomeAssistant) -> None:
    """Ignoring holds for the named firmware only."""
    ask = AsyncMock(return_value=FOUND)
    entry = _entry(hass, get_new_firmware=ask)
    await async_check_new_firmware(hass=hass, entry=entry)
    ir.async_ignore_issue(hass, DOMAIN, new_firmware_issue_id(entry_id=ENTRY_ID), True)
    await async_check_new_firmware(hass=hass, entry=entry)
    issue = _issue(hass)
    assert issue is not None
    assert issue.dismissed_version is not None

    ask.return_value = ("HmIP-SAM 1.4.8",)
    await async_check_new_firmware(hass=hass, entry=entry)
    issue = _issue(hass)
    assert issue is not None
    assert issue.dismissed_version is None


async def test_switched_off_notifications_and_other_backends(hass: HomeAssistant) -> None:
    """Nothing is shown with system notifications off or without ``device_firmware``."""
    ask = AsyncMock(return_value=FOUND)
    entry = _entry(hass, get_new_firmware=ask, **{CONF_ENABLE_SYSTEM_NOTIFICATIONS: False})
    await async_check_new_firmware(hass=hass, entry=entry)
    assert _issue(hass) is None
    entry.runtime_data = SimpleNamespace(central=SimpleNamespace())
    await async_check_new_firmware(hass=hass, entry=entry)
    assert _issue(hass) is None


async def test_checks_at_start_and_every_few_hours(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """The entry is checked when it starts and again later."""
    ask = AsyncMock(return_value=())
    entry = _entry(hass, get_new_firmware=ask)
    async_follow_new_firmware(hass=hass, entry=entry)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert ask.await_count == 1
    ask.return_value = FOUND
    freezer.tick(timedelta(hours=6, seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert _issue(hass) is not None
