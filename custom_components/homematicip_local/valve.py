"""Valve platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import logging
from typing import Any, Final, override

from aiohomematic.const import DataPointCategory, DataPointType
from aiohomematic.model.custom import CustomDpIpIrrigationValve
from homeassistant.components.valve.const import ValveEntityFeature
from homeassistant.components.valve.entity import ValveEntity
from homeassistant.const import STATE_CLOSED, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HomematicConfigEntry
from .backend_types import CUSTOM_DP_IP_IRRIGATION_VALVE
from .control_unit import ControlUnit, signal_new_data_point
from .entity_adds import async_create_entities, async_track_entity_adds
from .generic_entity import AioHomematicGenericEntity, AioHomematicGenericRestoreEntity
from .support import handle_homematic_errors

_LOGGER = logging.getLogger(__name__)
ATTR_CHANNEL_STATE: Final = "channel_state"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Homematic(IP) Local for OpenCCU valve platform."""
    control_unit: ControlUnit = entry.runtime_data
    async_add_entities = async_track_entity_adds(hass=hass, entry=entry, async_add_entities=async_add_entities)

    @callback
    def async_add_valve(data_points: tuple[CustomDpIpIrrigationValve, ...]) -> None:
        """Add valve from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_VALVE: Adding %i data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicValve(
                control_unit=control_unit,
                data_point=data_point,
            ),
        ):
            async_add_entities(entities)

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.VALVE),
            target=async_add_valve,
        )
    )

    async_add_valve(
        data_points=control_unit.get_new_data_points(
            data_point_type=DataPointType.VALVE,
        )
    )


class AioHomematicValve(AioHomematicGenericRestoreEntity[CustomDpIpIrrigationValve], ValveEntity):
    """Representation of the HomematicIP valve entity."""

    __no_recored_attributes = AioHomematicGenericEntity.NO_RECORDED_ATTRIBUTES
    __no_recored_attributes.update({ATTR_CHANNEL_STATE})
    _unrecorded_attributes = frozenset(__no_recored_attributes)

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes of the generic entity."""
        attributes = super().extra_state_attributes
        if isinstance(self._data_point, CUSTOM_DP_IP_IRRIGATION_VALVE) and (
            self._data_point.group_value and self._data_point.value != self._data_point.group_value
        ):
            attributes[ATTR_CHANNEL_STATE] = self._data_point.group_value
        return attributes

    @property
    @override
    def is_closed(self) -> bool | None:
        """Return if the valve is closed or not."""
        if self._data_point.is_valid:
            return None if (value := self._data_point.value) is None else value is False
        if (
            self.is_restored
            and self._restored_state
            and (restored_state := self._restored_state.state)
            not in (
                STATE_UNKNOWN,
                STATE_UNAVAILABLE,
            )
        ):
            return restored_state == STATE_CLOSED
        return None

    @property
    @override
    def reports_position(self) -> bool:
        """Return True if entity reports position, False otherwise."""
        return False

    @property
    @override
    def supported_features(self) -> ValveEntityFeature:
        """Return the list of supported features."""
        return ValveEntityFeature.OPEN | ValveEntityFeature.CLOSE

    @override
    @handle_homematic_errors
    async def async_close_valve(self) -> None:
        """Close the valve."""
        await self._data_point.close()

    @override
    @handle_homematic_errors
    async def async_open_valve(self) -> None:
        """Open the valve."""
        await self._data_point.open()

    async def async_set_on_time(self, on_time: float) -> None:
        """Stage the on time for the next opening."""
        self._async_stage_on_time(on_time=on_time)
