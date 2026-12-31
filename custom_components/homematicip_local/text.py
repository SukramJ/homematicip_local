"""Text platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import logging
from typing import override

from aiohomematic.const import DataPointCategory, DataPointType
from aiohomematic.model.generic import DpText
from aiohomematic.model.hub import SysvarDpText
from homeassistant.components.text import TextEntity
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HomematicConfigEntry
from .control_unit import ControlUnit, signal_new_data_point
from .entity_adds import async_create_entities, async_track_entity_adds
from .generic_entity import AioHomematicGenericRestoreEntity, AioHomematicGenericSysvarEntity
from .support import handle_homematic_errors

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Homematic(IP) Local for OpenCCU text platform."""
    control_unit: ControlUnit = entry.runtime_data
    async_add_entities = async_track_entity_adds(hass=hass, entry=entry, async_add_entities=async_add_entities)

    @callback
    def async_add_text(data_points: tuple[DpText, ...]) -> None:
        """Add text from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_TEXT: Adding %i data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicText(
                control_unit=control_unit,
                data_point=data_point,
            ),
        ):
            async_add_entities(entities)

    @callback
    def async_add_hub_text(data_points: tuple[SysvarDpText, ...]) -> None:
        """Add sysvar text from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_HUB_TEXT: Adding %i data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicSysvarText(control_unit=control_unit, data_point=data_point),
        ):
            async_add_entities(entities)

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.TEXT),
            target=async_add_text,
        )
    )
    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.HUB_TEXT),
            target=async_add_hub_text,
        )
    )

    async_add_text(
        data_points=control_unit.get_new_data_points(
            data_point_type=DataPointType.TEXT, category=DataPointCategory.TEXT
        )
    )

    async_add_hub_text(data_points=control_unit.get_new_hub_data_points(data_point_type=SysvarDpText))


def _shorten(*, value: str | None, length: int) -> str | None:
    """Return the text in a length Home Assistant takes as a state."""
    return None if value is None else value[:length]


class AioHomematicText(AioHomematicGenericRestoreEntity[DpText], TextEntity):
    """Representation of the HomematicIP text entity."""

    @property
    @override
    def native_value(self) -> str | None:
        """Return the value reported by the text."""
        if self._data_point.is_valid:
            return _shorten(value=self._data_point.value, length=self.max)
        if (
            self.is_restored
            and self._restored_state
            and (restored_state := self._restored_state.state)
            not in (
                STATE_UNKNOWN,
                STATE_UNAVAILABLE,
            )
        ):
            return restored_state
        return None

    @override
    @handle_homematic_errors
    async def async_set_value(self, value: str) -> None:
        """Send the text."""
        await self._data_point.send_value(value=value)


class AioHomematicSysvarText(AioHomematicGenericSysvarEntity[SysvarDpText], TextEntity):
    """Representation of the HomematicIP hub text entity."""

    @property
    @override
    def native_value(self) -> str | None:
        """Return the value reported by the text."""
        return _shorten(value=self._data_point.value, length=self.max)

    @override
    @handle_homematic_errors
    async def async_set_value(self, value: str) -> None:
        """Send the text."""
        await self._data_point.send_variable(value=value)
