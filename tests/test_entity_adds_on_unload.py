"""Tests for unloading the entry while a platform is still adding entities."""

from __future__ import annotations

import asyncio
from typing import Any
from unittest.mock import patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from aiohomematic.const import DataPointCategory
from custom_components.homematicip_local.const import DOMAIN
from custom_components.homematicip_local.control_unit import signal_new_data_point
from custom_components.homematicip_local.entity_adds import async_cancel_entity_adds
from homeassistant.components.lock import LockEntity
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send

_FIRST = "lock.first"
_SECOND = "lock.second"


class _SlowLock(LockEntity):
    """A lock whose initial load blocks until it is released, like a read from the backend."""

    _attr_is_locked = True
    _attr_should_poll = False
    gate: asyncio.Event

    def __init__(self, *, control_unit: Any, data_point: str) -> None:
        """Initialize the lock."""
        self._attr_unique_id = f"{DOMAIN}_{data_point}"
        self.entity_id = f"lock.{data_point}"

    async def async_added_to_hass(self) -> None:
        """Wait for the initial value."""
        await self.gate.wait()


async def test_unload_leaves_no_entity_behind(
    hass: HomeAssistant,
    mock_loaded_config_entry: MockConfigEntry,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """
    An entity still queued when the entry unloads must not outlive it.

    Home Assistant removes the entities a platform holds at that moment. One added
    afterwards stayed for good: bound to the stopped central, and blocking its
    successor on every reload with "does not generate unique IDs".
    """
    entry_id = mock_loaded_config_entry.entry_id
    signal = signal_new_data_point(entry_id=entry_id, platform=DataPointCategory.LOCK)
    _SlowLock.gate = asyncio.Event()

    with patch("custom_components.homematicip_local.lock.AioHomematicLock", _SlowLock):
        async_dispatcher_send(hass, signal, ("first", "second"))
        unload = hass.async_create_task(hass.config_entries.async_unload(entry_id))
        for _ in range(20):
            await asyncio.sleep(0)
        _SlowLock.gate.set()
        assert await unload is True
        await hass.async_block_till_done()

    assert mock_loaded_config_entry.state is ConfigEntryState.NOT_LOADED
    for entity_id in (_FIRST, _SECOND):
        state = hass.states.get(entity_id)
        assert state is None or state.state == STATE_UNAVAILABLE, entity_id
    assert "does not generate unique IDs" not in caplog.text


async def test_entities_announced_during_the_unload_are_not_added(
    hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry
) -> None:
    """A data point announced after the unload began gets no entity."""
    entry_id = mock_loaded_config_entry.entry_id
    _SlowLock.gate = asyncio.Event()
    _SlowLock.gate.set()

    await async_cancel_entity_adds(hass=hass, entry=mock_loaded_config_entry)
    with patch("custom_components.homematicip_local.lock.AioHomematicLock", _SlowLock):
        async_dispatcher_send(
            hass, signal_new_data_point(entry_id=entry_id, platform=DataPointCategory.LOCK), ("first",)
        )
        await hass.async_block_till_done()

    assert hass.states.get(_FIRST) is None


async def test_entities_announced_while_loaded_are_added(
    hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry
) -> None:
    """A data point announced at runtime gets its entity."""
    entry_id = mock_loaded_config_entry.entry_id
    _SlowLock.gate = asyncio.Event()
    _SlowLock.gate.set()

    with patch("custom_components.homematicip_local.lock.AioHomematicLock", _SlowLock):
        async_dispatcher_send(
            hass, signal_new_data_point(entry_id=entry_id, platform=DataPointCategory.LOCK), ("first", "second")
        )
        await hass.async_block_till_done()

    assert hass.states.get(_FIRST) is not None
    assert hass.states.get(_SECOND) is not None
