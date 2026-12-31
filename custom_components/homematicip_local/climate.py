"""Climate platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
import logging
from typing import Any, Final, override

from aiohomematic.const import DataPointCategory, DataPointType
from aiohomematic.interfaces import ClimateWeekProfileDataPointProtocol
from aiohomematic.model.custom import PROFILE_PREFIX, BaseCustomDpClimate, ClimateActivity, ClimateMode, ClimateProfile
from homeassistant.components.climate import ClimateEntity, ClimateEntityStateAttribute
from homeassistant.components.climate.const import (
    PRESET_AWAY,
    PRESET_BOOST,
    PRESET_COMFORT,
    PRESET_ECO,
    PRESET_NONE,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import (
    ATTR_CONFIG_ENTRY_ID,
    ATTR_TEMPERATURE,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HomematicConfigEntry
from .backend_types import CUSTOM_DP_IP_THERMOSTAT
from .const import CLIMATE_SCHEDULE_API_VERSION, DOMAIN
from .control_unit import ControlUnit, signal_new_data_point
from .entity_adds import async_create_entities, async_track_entity_adds
from .generic_entity import ATTR_SCHEDULE_DATA, AioHomematicGenericEntity, AioHomematicGenericRestoreEntity
from .support import handle_homematic_errors

_LOGGER = logging.getLogger(__name__)

ATTR_CURRENT_SCHEDULE_PROFILE: Final = "current_schedule_profile"
ATTR_DEVICE_ACTIVE_PROFILE_INDEX: Final = "device_active_profile_index"
ATTR_AVAILABLE_PROFILES: Final = "available_profiles"
ATTR_OPTIMUM_START_STOP: Final = "optimum_start_stop"
ATTR_SCHEDULE_API_VERSION: Final = "schedule_api_version"
ATTR_TEMPERATURE_OFFSET: Final = "temperature_offset"

SUPPORTED_HA_PRESET_MODES: Final = [
    PRESET_AWAY,
    PRESET_BOOST,
    PRESET_COMFORT,
    PRESET_ECO,
    PRESET_NONE,
]

HM_TO_HA_HVAC_MODE: Mapping[ClimateMode, HVACMode] = {
    ClimateMode.AUTO: HVACMode.AUTO,
    ClimateMode.COOL: HVACMode.COOL,
    ClimateMode.HEAT: HVACMode.HEAT,
    ClimateMode.OFF: HVACMode.OFF,
}

HA_TO_HM_HVAC_MODE: Mapping[HVACMode, ClimateMode] = {v: k for k, v in HM_TO_HA_HVAC_MODE.items()}

HM_TO_HA_ACTION: Mapping[ClimateActivity, HVACAction] = {
    ClimateActivity.COOL: HVACAction.COOLING,
    ClimateActivity.HEAT: HVACAction.HEATING,
    ClimateActivity.IDLE: HVACAction.IDLE,
    ClimateActivity.OFF: HVACAction.OFF,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Homematic(IP) Local for OpenCCU climate platform."""
    control_unit: ControlUnit = entry.runtime_data
    async_add_entities = async_track_entity_adds(hass=hass, entry=entry, async_add_entities=async_add_entities)

    @callback
    def async_add_climate(data_points: tuple[BaseCustomDpClimate, ...]) -> None:
        """Add climate from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_CLIMATE: Adding %i data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicClimate(
                control_unit=control_unit,
                data_point=data_point,
            ),
        ):
            async_add_entities(entities)

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.CLIMATE),
            target=async_add_climate,
        )
    )

    async_add_climate(data_points=control_unit.get_new_data_points(data_point_type=DataPointType.CLIMATE))


class AioHomematicClimate(AioHomematicGenericRestoreEntity[BaseCustomDpClimate], ClimateEntity):
    """Representation of the HomematicIP climate entity."""

    _attr_translation_key = "hmip_climate"
    _enable_turn_on_off_backwards_compatibility: bool = False
    __no_recored_attributes = AioHomematicGenericEntity.NO_RECORDED_ATTRIBUTES
    __no_recored_attributes.update(
        {
            ATTR_AVAILABLE_PROFILES,
            ATTR_DEVICE_ACTIVE_PROFILE_INDEX,
            ATTR_OPTIMUM_START_STOP,
            ATTR_TEMPERATURE_OFFSET,
        }
    )
    _unrecorded_attributes = frozenset(__no_recored_attributes)

    def __init__(
        self,
        control_unit: ControlUnit,
        data_point: BaseCustomDpClimate,
    ) -> None:
        """Initialize the climate entity."""
        super().__init__(
            control_unit=control_unit,
            data_point=data_point,
        )
        self._attr_native_temperature_unit = UnitOfTemperature.CELSIUS
        self._attr_target_temperature_step = data_point.target_temperature_step
        self._week_profile_data_point: ClimateWeekProfileDataPointProtocol | None = (
            self._data_point.device.climate_week_profile_data_point
        )

    @property
    @override
    def current_humidity(self) -> int | None:
        """Return the current humidity."""
        if self._data_point.is_valid:
            return self._data_point.current_humidity
        if self.is_restored and self._restored_state:
            return self._restored_state.attributes.get(ClimateEntityStateAttribute.CURRENT_HUMIDITY)
        return None

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes of the climate entity."""
        attributes = super().extra_state_attributes
        if (
            hasattr(self._data_point, "temperature_offset")
            and (temperature_offset := self._data_point.temperature_offset) is not None
        ):
            attributes[ATTR_TEMPERATURE_OFFSET] = temperature_offset
        if (
            hasattr(self._data_point, "optimum_start_stop")
            and (optimum_start_stop := self._data_point.optimum_start_stop) is not None
        ):
            attributes[ATTR_OPTIMUM_START_STOP] = optimum_start_stop

        # Add schedule attributes if this entity supports schedules
        if (wp_dp := self._week_profile_data_point) is not None:
            attributes[ATTR_AVAILABLE_PROFILES] = [profile.value for profile in wp_dp.available_profiles]
            attributes[ATTR_CONFIG_ENTRY_ID] = self._cu.entry_id
            attributes[ATTR_CURRENT_SCHEDULE_PROFILE] = wp_dp.current_schedule_profile
            attributes[ATTR_DEVICE_ACTIVE_PROFILE_INDEX] = wp_dp.device_active_profile_index
            attributes[ATTR_SCHEDULE_API_VERSION] = CLIMATE_SCHEDULE_API_VERSION
            if schedule_data := wp_dp.current_profile_schedule:
                attributes[ATTR_SCHEDULE_DATA] = schedule_data

        return attributes

    @property
    @override
    def hvac_action(self) -> HVACAction | None:
        """Return the hvac action."""
        if self._data_point.activity and self._data_point.activity in HM_TO_HA_ACTION:
            return HM_TO_HA_ACTION[self._data_point.activity]
        if isinstance(self._data_point, CUSTOM_DP_IP_THERMOSTAT) and (
            self.data_point._peer_level_dp is not None  # noqa: SLF001
            or self.data_point._peer_state_dp is not None  # noqa: SLF001
        ):
            return HVACAction.IDLE
        return None

    @property
    @override
    def hvac_mode(self) -> HVACMode | None:
        """Return hvac mode."""
        if self._data_point.is_valid:
            if self._data_point.mode in HM_TO_HA_HVAC_MODE:
                return HM_TO_HA_HVAC_MODE[self._data_point.mode]
            return HVACMode.OFF
        if (
            self.is_restored
            and self._restored_state
            and (restored_state := self._restored_state.state)
            not in (
                STATE_UNKNOWN,
                STATE_UNAVAILABLE,
            )
        ):
            return HVACMode(value=restored_state)
        return None

    @property
    @override
    def hvac_modes(self) -> list[HVACMode]:
        """Return the list of available hvac modes."""
        return [HM_TO_HA_HVAC_MODE[mode] for mode in self._data_point.modes if mode in HM_TO_HA_HVAC_MODE]

    @property
    @override
    def max_temp(self) -> float:
        """Return the maximum temperature."""
        return self._data_point.max_temp

    @property
    @override
    def min_temp(self) -> float:
        """Return the minimum temperature."""
        return self._data_point.min_temp

    @property
    @override
    def native_current_temperature(self) -> float | None:
        """Return the current temperature in the native unit (Celsius)."""
        if self._data_point.is_valid:
            return self._data_point.current_temperature
        if self.is_restored and self._restored_state:
            return self._restored_state.attributes.get(ClimateEntityStateAttribute.CURRENT_TEMPERATURE)
        return None

    @property
    @override
    def native_target_temperature(self) -> float | None:
        """Return the temperature we try to reach, in the native unit (Celsius)."""
        if self._data_point.is_valid:
            return self._data_point.target_temperature
        if self.is_restored and self._restored_state:
            return self._restored_state.attributes.get(ATTR_TEMPERATURE)
        return None

    @property
    @override
    def preset_mode(self) -> str | None:
        """Return the current preset mode."""
        if (self._data_point.is_valid and self._data_point.profile in SUPPORTED_HA_PRESET_MODES) or str(
            self._data_point.profile
        ).startswith(PROFILE_PREFIX):
            return self._data_point.profile
        if self.is_restored and self._restored_state:
            return self._restored_state.attributes.get(ClimateEntityStateAttribute.PRESET_MODE)
        return None

    @property
    @override
    def preset_modes(self) -> list[str]:
        """Return a list of available preset modes incl. hmip profiles."""
        preset_modes = []
        for profile in self._data_point.profiles:
            if profile in SUPPORTED_HA_PRESET_MODES:
                preset_modes.append(profile.value)
            if str(profile).startswith(PROFILE_PREFIX):
                preset_modes.append(profile.value)
        return preset_modes

    @property
    @override
    def supported_features(self) -> ClimateEntityFeature:
        """Return the list of supported features."""
        supported_features = (
            ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.TURN_OFF | ClimateEntityFeature.TURN_ON
        )
        if self._data_point.capabilities.profiles:
            supported_features |= ClimateEntityFeature.PRESET_MODE
        return supported_features

    @handle_homematic_errors
    async def async_disable_away_mode(self) -> None:
        """Disable the away mode on thermostat."""
        await self._data_point.disable_away_mode()

    @handle_homematic_errors
    async def async_enable_away_mode_by_calendar(
        self,
        end: datetime,
        away_temperature: float,
        start: datetime | None = None,
    ) -> None:
        """Enable the away mode by calendar on thermostat."""
        start = start or datetime.now() - timedelta(minutes=10)
        await self._data_point.enable_away_mode_by_calendar(start=start, end=end, away_temperature=away_temperature)

    @handle_homematic_errors
    async def async_enable_away_mode_by_duration(self, hours: int, away_temperature: float) -> None:
        """Enable the away mode by duration on thermostat."""
        await self._data_point.enable_away_mode_by_duration(hours=hours, away_temperature=away_temperature)

    @override
    @handle_homematic_errors
    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set new target hvac mode."""
        if hvac_mode not in HA_TO_HM_HVAC_MODE:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="hvac_mode_not_supported",
                translation_placeholders={"entity_id": self.entity_id, "hvac_mode": hvac_mode},
            )
        await self._data_point.set_mode(mode=HA_TO_HM_HVAC_MODE[hvac_mode])

    @override
    @handle_homematic_errors
    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set new preset mode."""
        if preset_mode not in self.preset_modes:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="preset_mode_not_supported",
                translation_placeholders={
                    "entity_id": self.entity_id,
                    "preset_mode": preset_mode,
                    "hvac_mode": str(self.hvac_mode),
                },
            )
        await self._data_point.set_profile(profile=ClimateProfile(preset_mode))

    @override
    @handle_homematic_errors
    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set new target temperature."""
        if (temperature := kwargs.get(ATTR_TEMPERATURE)) is None:
            return
        await self._data_point.set_temperature(temperature=temperature)
