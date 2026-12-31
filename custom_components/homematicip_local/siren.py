"""Siren platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import logging
from typing import Any, override

from aiohomematic.const import DataPointCategory, DataPointType
from aiohomematic.interfaces.custom import SoundPlayerDataPointProtocol
from aiohomematic.model.custom import BaseCustomDpSiren, PlaySoundArgs, SirenOnArgs
from homeassistant.components.siren import SirenEntity, SirenServiceArgument
from homeassistant.components.siren.const import SirenEntityFeature
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HomematicConfigEntry
from .const import DOMAIN
from .control_unit import ControlUnit, signal_new_data_point
from .entity_adds import async_create_entities, async_track_entity_adds
from .generic_entity import AioHomematicGenericEntity, AioHomematicGenericRestoreEntity
from .services import ATTR_AVAILABLE_SOUNDFILES, ATTR_CURRENT_SOUNDFILE, ATTR_HAS_SOUNDFILES, ATTR_LIGHT
from .support import handle_homematic_errors

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Homematic(IP) Local for OpenCCU siren platform."""
    control_unit: ControlUnit = entry.runtime_data
    async_add_entities = async_track_entity_adds(hass=hass, entry=entry, async_add_entities=async_add_entities)

    @callback
    def async_add_siren(data_points: tuple[BaseCustomDpSiren, ...]) -> None:
        """Add siren from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_SIREN: Adding %i data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicSiren(
                control_unit=control_unit,
                data_point=data_point,
            ),
        ):
            async_add_entities(entities)

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.SIREN),
            target=async_add_siren,
        )
    )

    async_add_siren(data_points=control_unit.get_new_data_points(data_point_type=DataPointType.SIREN))


class AioHomematicSiren(AioHomematicGenericRestoreEntity[BaseCustomDpSiren], SirenEntity):
    """Representation of the HomematicIP siren entity."""

    _attr_supported_features = SirenEntityFeature.TURN_OFF | SirenEntityFeature.TURN_ON

    __no_recored_attributes = AioHomematicGenericEntity.NO_RECORDED_ATTRIBUTES
    __no_recored_attributes.update({ATTR_AVAILABLE_SOUNDFILES, ATTR_CURRENT_SOUNDFILE, ATTR_HAS_SOUNDFILES})
    _unrecorded_attributes = frozenset(__no_recored_attributes)

    def __init__(
        self,
        control_unit: ControlUnit,
        data_point: BaseCustomDpSiren,
    ) -> None:
        """Initialize the siren entity."""
        super().__init__(
            control_unit=control_unit,
            data_point=data_point,
        )
        if data_point.capabilities.tones:
            self._attr_supported_features |= SirenEntityFeature.TONES
        if data_point.capabilities.duration:
            self._attr_supported_features |= SirenEntityFeature.DURATION

    @property
    def available_lights(self) -> list[int | str] | dict[int, str] | None:
        """Return a list of available lights."""
        return self._data_point.available_lights  # type: ignore[return-value]

    @property
    @override
    def available_tones(self) -> list[int | str] | dict[int, str] | None:
        """Return a list of available tones."""
        return self._data_point.available_tones  # type: ignore[return-value]

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the generic attributes, for a sound player also those of its sound files."""
        attributes = super().extra_state_attributes
        if isinstance(self._data_point, SoundPlayerDataPointProtocol):
            attributes[ATTR_AVAILABLE_SOUNDFILES] = self._data_point.available_soundfiles
            attributes[ATTR_CURRENT_SOUNDFILE] = self._data_point.current_soundfile
            attributes[ATTR_HAS_SOUNDFILES] = self._data_point.capabilities.soundfiles
        return attributes

    @property
    @override
    def is_on(self) -> bool | None:
        """Return true if siren is on."""
        if self._data_point.is_valid:
            return self._data_point.is_on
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
    async def async_play_sound(
        self,
        *,
        soundfile: str | int | None = None,
        volume: float | None = None,
        on_time: float | None = None,
        ramp_time: float | None = None,
        repetitions: int | None = None,
    ) -> None:
        """Play a sound on HmIP-MP3P devices."""
        if not isinstance(self._data_point, SoundPlayerDataPointProtocol):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="not_a_sound_player",
                translation_placeholders={"entity_id": self.entity_id},
            )

        kwargs: PlaySoundArgs = {}
        if soundfile is not None:
            kwargs["soundfile"] = soundfile
        if volume is not None:
            kwargs["volume"] = volume
        if on_time is not None:
            kwargs["on_time"] = on_time
        if ramp_time is not None:
            kwargs["ramp_time"] = ramp_time
        if repetitions is not None:
            kwargs["repetitions"] = repetitions

        await self._data_point.play_sound(**kwargs)

    @handle_homematic_errors
    async def async_stop_sound(self) -> None:
        """Stop sound playback on HmIP-MP3P devices."""
        if not isinstance(self._data_point, SoundPlayerDataPointProtocol):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="not_a_sound_player",
                translation_placeholders={"entity_id": self.entity_id},
            )

        await self._data_point.stop_sound()

    @override
    @handle_homematic_errors
    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the device off."""
        await self._data_point.turn_off()

    @override
    @handle_homematic_errors
    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the device on."""
        hm_kwargs = SirenOnArgs()
        if tone := kwargs.get(SirenServiceArgument.TONE):
            hm_kwargs["acoustic_alarm"] = tone
        if light := kwargs.get(ATTR_LIGHT):
            hm_kwargs["optical_alarm"] = light
        if duration := kwargs.get(SirenServiceArgument.DURATION):
            hm_kwargs["duration"] = duration
        await self._data_point.turn_on(**hm_kwargs)
