"""Switch platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import logging
from typing import Any, Final, override

from aiohomematic.const import DataPointCategory, DataPointType
from aiohomematic.interfaces import ScheduleChannelSwitchProtocol
from aiohomematic.model.custom import CustomDpSwitch
from aiohomematic.model.generic import DpSwitch
from aiohomematic.model.hub import ProgramDpSwitch, SysvarDpSwitch
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HomematicConfigEntry
from .backend_types import CUSTOM_DP_SWITCH, PROGRAM_DP_SWITCH, SYSVAR_DP_SWITCH
from .control_unit import ControlUnit, signal_new_data_point
from .entity_adds import async_create_entities, async_track_entity_adds
from .generic_entity import (
    AioHomematicGenericEntity,
    AioHomematicGenericProgramEntity,
    AioHomematicGenericRestoreEntity,
    AioHomematicGenericSysvarEntity,
    get_schedule_name,
)
from .permissions import async_require_admin, is_access_right_data_point
from .support import handle_homematic_errors

_LOGGER = logging.getLogger(__name__)
ATTR_CHANNEL_STATE: Final = "channel_state"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Homematic(IP) Local for OpenCCU switch platform."""
    control_unit: ControlUnit = entry.runtime_data
    async_add_entities = async_track_entity_adds(hass=hass, entry=entry, async_add_entities=async_add_entities)

    @callback
    def async_add_switch(data_points: tuple[CustomDpSwitch | DpSwitch, ...]) -> None:
        """Add switch from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_SWITCH: Adding %i data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicSwitch(
                control_unit=control_unit,
                data_point=data_point,
            ),
        ):
            async_add_entities(entities)

    @callback
    def async_add_hub_switch(data_points: tuple[SysvarDpSwitch | ProgramDpSwitch, ...]) -> None:
        """Add sysvar switch from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_HUB_SWITCH: Adding %i data points", len(data_points))

        if sysvar_entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: (
                AioHomematicSysvarSwitch(control_unit=control_unit, data_point=data_point)
                if isinstance(data_point, SYSVAR_DP_SWITCH)
                else None
            ),
        ):
            async_add_entities(sysvar_entities)

        if program_entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: (
                AioHomematicProgramSwitch(control_unit=control_unit, data_point=data_point)
                if isinstance(data_point, PROGRAM_DP_SWITCH)
                else None
            ),
        ):
            async_add_entities(program_entities)

    @callback
    def async_add_schedule_switch(data_points: tuple[ScheduleChannelSwitchProtocol, ...]) -> None:
        """Add schedule channel switch from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_SCHEDULE_SWITCH: Adding %i data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicScheduleSwitch(control_unit=control_unit, data_point=data_point),
        ):
            async_add_entities(entities)

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.SWITCH),
            target=async_add_switch,
        )
    )
    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.HUB_SWITCH),
            target=async_add_hub_switch,
        )
    )
    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.SCHEDULE_SWITCH),
            target=async_add_schedule_switch,
        )
    )

    async_add_schedule_switch(
        data_points=control_unit.get_new_data_points(
            data_point_type=DataPointType.SWITCH,
            category=DataPointCategory.SCHEDULE_SWITCH,
        )
    )

    async_add_switch(
        data_points=control_unit.get_new_data_points(
            data_point_type=DataPointType.SWITCH,
        )
    )

    async_add_hub_switch(data_points=control_unit.get_new_hub_data_points(data_point_type=SysvarDpSwitch))
    # async_add_hub_switch(data_points=control_unit.get_new_hub_data_points(data_point_type=ProgramDpSwitch))


class AioHomematicSwitch(AioHomematicGenericRestoreEntity[CustomDpSwitch | DpSwitch], SwitchEntity):
    """Representation of the HomematicIP switch entity."""

    __no_recored_attributes = AioHomematicGenericEntity.NO_RECORDED_ATTRIBUTES
    __no_recored_attributes.update({ATTR_CHANNEL_STATE})
    _unrecorded_attributes = frozenset(__no_recored_attributes)

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes of the generic entity."""
        attributes = super().extra_state_attributes
        if isinstance(self._data_point, CUSTOM_DP_SWITCH) and (
            self._data_point.group_value and self._data_point.value != self._data_point.group_value
        ):
            attributes[ATTR_CHANNEL_STATE] = self._data_point.group_value
        return attributes

    @property
    @override
    def is_on(self) -> bool | None:
        """Return true if switch is on."""
        if self._data_point.is_valid:
            return None if (value := self._data_point.value) is None else bool(value)
        if (
            self.is_restored
            and self._restored_state
            and (restored_state := self._restored_state.state)
            not in (
                STATE_UNKNOWN,
                STATE_UNAVAILABLE,
            )
        ):
            return restored_state == STATE_ON
        return None

    @handle_homematic_errors
    async def async_set_on_time(self, on_time: float) -> None:
        """Stage the on time for the next switch-on."""
        self._async_stage_on_time(on_time=on_time)

    @override
    @handle_homematic_errors
    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self._async_check_access_right()
        await self._data_point.turn_off()

    @override
    @handle_homematic_errors
    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        await self._async_check_access_right()
        await self._data_point.turn_on()

    async def _async_check_access_right(self) -> None:
        """Leave a switch that grants or revokes access to administrators and automations."""
        if is_access_right_data_point(self._data_point):
            await async_require_admin(hass=self.hass, context=self._context)


class AioHomematicSysvarSwitch(AioHomematicGenericSysvarEntity[SysvarDpSwitch], SwitchEntity):
    """Representation of the HomematicIP sysvar switch entity."""

    @property
    @override
    def is_on(self) -> bool | None:
        """Return true if switch is on."""
        return None if (value := self._data_point.value) is None else bool(value)

    @override
    @handle_homematic_errors
    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self._data_point.send_variable(value=False)

    @override
    @handle_homematic_errors
    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        await self._data_point.send_variable(value=True)


class AioHomematicScheduleSwitch(AioHomematicGenericEntity[ScheduleChannelSwitchProtocol], SwitchEntity):
    """Representation of the HomematicIP schedule channel switch entity."""

    @property
    @override
    def is_on(self) -> bool | None:
        """Return true if schedule is enabled for this channel."""
        return self._data_point.value

    @property
    @override
    def name(self) -> str | None:
        """Return the name of the entity."""
        channel_name = self._data_point.name_data.channel_name
        if self._cu.enable_sub_devices:
            # Sub-device is "Schedule"/"Zeitplan", entity name is just the channel name
            return channel_name or None
        # Without sub-devices, combine schedule name with channel name
        schedule_name = get_schedule_name(locale=self._data_point.device.config_provider.config.locale)
        if channel_name:
            return f"{schedule_name} {channel_name}"
        return schedule_name

    @override
    @handle_homematic_errors
    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable the schedule for this channel."""
        await self._data_point.turn_off()

    @override
    @handle_homematic_errors
    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable the schedule for this channel."""
        await self._data_point.turn_on()


class AioHomematicProgramSwitch(AioHomematicGenericProgramEntity[ProgramDpSwitch], SwitchEntity):
    """Representation of the HomematicIP program switch entity."""

    def __init__(
        self,
        control_unit: ControlUnit,
        data_point: ProgramDpSwitch,
    ) -> None:
        """Initialize the generic entity."""
        super().__init__(
            control_unit=control_unit,
            data_point=data_point,
        )
        self._data_point: ProgramDpSwitch = data_point

    @property
    @override
    def is_on(self) -> bool | None:
        """Return true if switch is on."""
        return None if (value := self._data_point.value) is None else value is True

    @override
    @handle_homematic_errors
    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self._data_point.turn_off()

    @override
    @handle_homematic_errors
    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        await self._data_point.turn_on()
