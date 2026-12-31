"""Binary sensor platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import logging
from typing import override

from aiohomematic.const import DataPointCategory, DataPointType
from aiohomematic.model.generic import DpBinarySensor
from aiohomematic.model.hub import SysvarDpBinarySensor
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HomematicConfigEntry
from .control_unit import ControlUnit, signal_new_data_point
from .entity_adds import async_create_entities, async_track_entity_adds
from .generic_entity import AioHomematicGenericRestoreEntity, AioHomematicGenericSysvarEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Homematic(IP) Local for OpenCCU binary_sensor platform."""
    control_unit: ControlUnit = entry.runtime_data
    async_add_entities = async_track_entity_adds(hass=hass, entry=entry, async_add_entities=async_add_entities)

    @callback
    def async_add_binary_sensor(data_points: tuple[DpBinarySensor, ...]) -> None:
        """Add binary_sensor from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_BINARY_SENSOR: Adding %i data points", len(data_points))
        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicBinarySensor(control_unit=control_unit, data_point=data_point),
        ):
            async_add_entities(entities)

    @callback
    def async_add_hub_binary_sensor(data_points: tuple[SysvarDpBinarySensor, ...]) -> None:
        """Add sysvar binary sensor from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_HUB_BINARY_SENSOR: Adding %i data points", len(data_points))
        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicSysvarBinarySensor(control_unit=control_unit, data_point=data_point),
        ):
            async_add_entities(entities)

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.BINARY_SENSOR),
            target=async_add_binary_sensor,
        )
    )
    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.HUB_BINARY_SENSOR),
            target=async_add_hub_binary_sensor,
        )
    )

    async_add_binary_sensor(data_points=control_unit.get_new_data_points(data_point_type=DataPointType.BINARY_SENSOR))

    async_add_hub_binary_sensor(data_points=control_unit.get_new_hub_data_points(data_point_type=SysvarDpBinarySensor))


class AioHomematicBinarySensor(AioHomematicGenericRestoreEntity[DpBinarySensor], BinarySensorEntity):
    """Representation of the Homematic(IP) Local for OpenCCU binary sensor."""

    @property
    @override
    def is_on(self) -> bool | None:
        """Return true if sensor is active."""
        if self._data_point.is_valid:
            return self._data_point.value
        if (
            self.is_restored
            and self._restored_state
            and (restored_state := self._restored_state.state) not in (STATE_UNKNOWN, STATE_UNAVAILABLE)
        ):
            return restored_state == STATE_ON
        return None


class AioHomematicSysvarBinarySensor(AioHomematicGenericSysvarEntity[SysvarDpBinarySensor], BinarySensorEntity):
    """Representation of the HomematicIP hub binary_sensor entity."""

    @property
    @override
    def is_on(self) -> bool | None:
        """Return the native value of the entity."""
        return None if (value := self._data_point.value) is None else bool(value)
