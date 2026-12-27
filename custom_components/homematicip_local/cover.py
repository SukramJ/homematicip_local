"""binary_sensor for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import logging
from typing import Any, Final, TypeVar, override

from aiohomematic.const import DataPointCategory, DataPointType
from aiohomematic.interfaces.custom import CoverDataPointProtocol, GarageDataPointProtocol, TiltCoverDataPointProtocol
from aiohomematic.model.data_point import CallParameterCollector
from homeassistant.components.cover import CoverEntity, CoverEntityStateAttribute, CoverServiceArgument
from homeassistant.const import STATE_CLOSED, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HomematicConfigEntry
from .control_unit import ControlUnit, signal_new_data_point
from .entity_adds import async_track_entity_adds
from .generic_entity import AioHomematicGenericEntity, AioHomematicGenericRestoreEntity
from .support import handle_homematic_errors

ATTR_CHANNEL_POSITION: Final = "channel_position"
ATTR_CHANNEL_TILT_POSITION: Final = "channel_tilt_position"

_LOGGER = logging.getLogger(__name__)

# Bound to the category protocols rather than the concrete classes: both
# backends satisfy them structurally, so the platform stops depending on
# which implementation produced the data point.
HmGenericCover = TypeVar("HmGenericCover", bound=CoverDataPointProtocol | GarageDataPointProtocol)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Homematic(IP) Local for OpenCCU cover platform."""
    control_unit: ControlUnit = entry.runtime_data
    async_add_entities = async_track_entity_adds(hass=hass, entry=entry, async_add_entities=async_add_entities)

    @callback
    def async_add_cover(data_points: tuple[HmGenericCover, ...]) -> None:
        """Add cover from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_COVER: Adding %i data points", len(data_points))
        entities: list[AioHomematicBaseCover[Any]] = []

        for data_point in data_points:
            # Dispatch on what the device can do, not on which class produced
            # it. The category protocols discriminate the three cases the same
            # way on both backends — verified structurally: only a garage
            # satisfies GarageDataPointProtocol, only a blind satisfies
            # TiltCoverDataPointProtocol, and every cover satisfies
            # CoverDataPointProtocol — so the order below is Garage, then tilt,
            # then plain cover.
            if isinstance(data_point, GarageDataPointProtocol):
                entities.append(
                    AioHomematicGarage(
                        control_unit=control_unit,
                        data_point=data_point,
                    )
                )
            elif isinstance(data_point, TiltCoverDataPointProtocol):
                # An IP blind configured as a shutter presents no tilt to the
                # user, so it becomes a plain cover. `operation_mode` lives on
                # the concrete IP-blind class and on no protocol, which is why
                # this reads it defensively rather than narrowing to a type.
                if getattr(data_point, "operation_mode", None) == "SHUTTER":
                    entities.append(
                        AioHomematicCover(
                            control_unit=control_unit,
                            data_point=data_point,
                        )
                    )
                else:
                    entities.append(
                        AioHomematicBlind(
                            control_unit=control_unit,
                            data_point=data_point,
                        )
                    )
            elif isinstance(data_point, CoverDataPointProtocol):
                entities.append(
                    AioHomematicCover(
                        control_unit=control_unit,
                        data_point=data_point,
                    )
                )

        if entities:
            async_add_entities(entities)

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.COVER),
            target=async_add_cover,
        )
    )

    async_add_cover(data_points=control_unit.get_new_data_points(data_point_type=DataPointType.COVER))


class AioHomematicBaseCover(AioHomematicGenericRestoreEntity[HmGenericCover], CoverEntity):
    """Representation of the HomematicIP cover entity."""

    __no_recored_attributes = AioHomematicGenericEntity.NO_RECORDED_ATTRIBUTES
    __no_recored_attributes.update({ATTR_CHANNEL_POSITION, ATTR_CHANNEL_TILT_POSITION})
    _unrecorded_attributes = frozenset(__no_recored_attributes)

    @property
    @override
    def current_cover_position(self) -> int | None:
        """Return current position of cover."""
        if self._data_point.is_valid:
            return self._data_point.current_position
        if self.is_restored and self._restored_state:
            return self._restored_state.attributes.get(CoverEntityStateAttribute.CURRENT_POSITION)
        return None

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes of the generic entity."""
        attributes = super().extra_state_attributes
        if (
            hasattr(self._data_point, "current_channel_position")
            and self._data_point.current_channel_position is not None
        ):
            attributes[ATTR_CHANNEL_POSITION] = self._data_point.current_channel_position

        return attributes

    @property
    @override
    def is_closed(self) -> bool | None:
        """Return if the cover is closed."""
        if self._data_point.is_valid:
            return self._data_point.is_closed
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
    def is_closing(self) -> bool | None:
        """Return if the cover is closing."""
        return self._data_point.is_closing

    @property
    @override
    def is_opening(self) -> bool | None:
        """Return if the cover is opening."""
        return self._data_point.is_opening

    @override
    @handle_homematic_errors
    async def async_close_cover(self, **kwargs: Any) -> None:
        """Close the cover."""
        await self._data_point.close()

    @override
    @handle_homematic_errors
    async def async_open_cover(self, **kwargs: Any) -> None:
        """Open the cover."""
        await self._data_point.open()

    @handle_homematic_errors
    async def async_set_cover_combined_position(
        self, position: int, tilt_position: int | None = None, wait_for_callback: int | None = None
    ) -> None:
        """Move the cover to a specific position incl. tilt."""
        collector = CallParameterCollector(client=self._data_point.device.client)
        await self._data_point.set_position(position=position, tilt_position=tilt_position, collector=collector)
        await collector.send_data(wait_for_callback=wait_for_callback)

    @override
    @handle_homematic_errors
    async def async_set_cover_position(self, **kwargs: Any) -> None:
        """Move the cover to a specific position."""
        # Hm cover is closed:1 -> open:0
        if CoverServiceArgument.POSITION in kwargs:
            position = int(kwargs[CoverServiceArgument.POSITION])
            await self._data_point.set_position(position=position)

    @override
    @handle_homematic_errors
    async def async_stop_cover(self, **kwargs: Any) -> None:
        """Stop the device if in motion."""
        await self._data_point.stop()


class AioHomematicCover(AioHomematicBaseCover[CoverDataPointProtocol]):
    """Representation of the HomematicIP cover entity."""


class AioHomematicBlind(AioHomematicBaseCover[TiltCoverDataPointProtocol]):
    """Representation of the HomematicIP blind entity."""

    @property
    @override
    def current_cover_tilt_position(self) -> int | None:
        """Return current tilt position of cover."""
        if self._data_point.is_valid:
            return self._data_point.current_tilt_position
        if self.is_restored and self._restored_state:
            return self._restored_state.attributes.get(CoverEntityStateAttribute.CURRENT_TILT_POSITION)
        return None

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes of the generic entity."""
        attributes = super().extra_state_attributes
        if self._data_point.current_channel_tilt_position is not None:
            attributes[ATTR_CHANNEL_TILT_POSITION] = self._data_point.current_channel_tilt_position

        return attributes

    @override
    @handle_homematic_errors
    async def async_close_cover_tilt(self, **kwargs: Any) -> None:
        """Close the tilt."""
        await self._data_point.close_tilt()

    @override
    @handle_homematic_errors
    async def async_open_cover_tilt(self, **kwargs: Any) -> None:
        """Open the tilt."""
        await self._data_point.open_tilt()

    @override
    @handle_homematic_errors
    async def async_set_cover_tilt_position(self, **kwargs: Any) -> None:
        """Move the cover to a specific tilt position."""
        if CoverServiceArgument.TILT_POSITION in kwargs:
            tilt_position = int(kwargs[CoverServiceArgument.TILT_POSITION])
            await self._data_point.set_position(tilt_position=tilt_position)

    @override
    @handle_homematic_errors
    async def async_stop_cover_tilt(self, **kwargs: Any) -> None:
        """Stop the device if in motion."""
        await self._data_point.stop_tilt()


class AioHomematicGarage(AioHomematicBaseCover[GarageDataPointProtocol]):
    """Representation of the HomematicIP garage entity."""
