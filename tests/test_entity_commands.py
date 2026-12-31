"""Tests for commands an entity cannot carry out and for values at the edge of what it can show."""

from __future__ import annotations

from datetime import timedelta
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant.common import async_fire_time_changed

from aiohomematic.model.custom import BaseCustomDpSiren, CustomDpDimmer, CustomDpSoundPlayerLed
from custom_components.homematicip_local.alarm_control_panel import AioHomematicAlarmControlPanel
from custom_components.homematicip_local.climate import AioHomematicClimate
from custom_components.homematicip_local.generic_entity import AioHomematicGenericHubEntity
from custom_components.homematicip_local.light import AioHomematicLight
from custom_components.homematicip_local.number import (
    AioHomematicActionNumber,
    AioHomematicCombinedNumber,
    AioHomematicNumber,
    AioHomematicSysvarNumber,
)
from custom_components.homematicip_local.sensor import AioHomematicSysvarSensor
from custom_components.homematicip_local.siren import AioHomematicSiren
from custom_components.homematicip_local.switch import AioHomematicSwitch
from custom_components.homematicip_local.text import AioHomematicSysvarText, AioHomematicText
from custom_components.homematicip_local.valve import AioHomematicValve
from homeassistant.components.climate.const import HVACMode
from homeassistant.components.recorder.db_schema import StateAttributes
from homeassistant.const import MATCH_ALL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

# pylint: disable=protected-access


def _entity[EntityT](entity_class: type[EntityT], *, spec: Any = None, **values: Any) -> EntityT:
    """Return an entity on a data point with the given values, without a control unit."""
    data_point = MagicMock(spec=spec)
    data_point.configure_mock(**values)
    entity = entity_class.__new__(entity_class)
    entity._data_point = data_point  # type: ignore[attr-defined]
    entity._multiplier = 1.0  # type: ignore[attr-defined]
    entity.entity_id = "domain.entity"  # type: ignore[attr-defined]
    return entity


class TestRefusedCommands:
    """A command that cannot be carried out reaches the caller as an error."""

    async def test_climate_mode(self) -> None:
        """A mode the backend does not know is refused."""
        climate = _entity(AioHomematicClimate, set_mode=AsyncMock())
        with pytest.raises(ServiceValidationError) as err:
            await climate.async_set_hvac_mode(HVACMode.DRY)
        assert err.value.translation_key == "hvac_mode_not_supported"
        climate._data_point.set_mode.assert_not_awaited()

    async def test_climate_preset(self) -> None:
        """A preset the thermostat does not offer at the moment is refused."""
        climate = _entity(AioHomematicClimate, profiles=(), set_profile=AsyncMock())
        with pytest.raises(ServiceValidationError) as err:
            await climate.async_set_preset_mode("boost")
        assert err.value.translation_key == "preset_mode_not_supported"
        climate._data_point.set_profile.assert_not_awaited()

    async def test_led_color(self) -> None:
        """The LED does not go on in another color than the requested one."""
        light = _entity(AioHomematicLight, spec=CustomDpSoundPlayerLed, turn_on=AsyncMock())
        with pytest.raises(ServiceValidationError) as err:
            await light.async_set_led(color="pink")
        assert err.value.translation_key == "led_color_not_supported"
        light._data_point.turn_on.assert_not_awaited()

    @pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
    @pytest.mark.parametrize(
        "entity_class",
        [AioHomematicActionNumber, AioHomematicCombinedNumber, AioHomematicNumber, AioHomematicSysvarNumber],
    )
    async def test_number_that_is_not_finite(self, entity_class: type, value: float) -> None:
        """A value the backend drops without an answer is refused before it is sent or stored."""
        number = _entity(entity_class, value=1.0, send_value=AsyncMock(), send_variable=AsyncMock())
        number._store = AsyncMock()
        with pytest.raises(ServiceValidationError) as err:
            await number.async_set_native_value(value)
        assert err.value.translation_key == "number_not_finite"
        assert number._data_point.value == 1.0
        number._data_point.send_value.assert_not_awaited()
        number._data_point.send_variable.assert_not_awaited()
        number._store.async_set_value.assert_not_awaited()

    @pytest.mark.parametrize(
        ("entity_class", "spec", "method"),
        [
            (AioHomematicLight, CustomDpDimmer, "async_set_led"),
            (AioHomematicSiren, BaseCustomDpSiren, "async_play_sound"),
            (AioHomematicSiren, BaseCustomDpSiren, "async_stop_sound"),
        ],
    )
    async def test_sound_player_command_on_another_device(self, entity_class: type, spec: type, method: str) -> None:
        """The sound player actions are refused for a device that is none."""
        with pytest.raises(ServiceValidationError) as err:
            await getattr(_entity(entity_class, spec=spec), method)()
        assert err.value.translation_key == "not_a_sound_player"
        assert err.value.translation_placeholders == {"entity_id": "domain.entity"}


class TestStagedOnTime:
    """The on time set for the switch-on that follows."""

    @pytest.mark.parametrize("entity_class", [AioHomematicLight, AioHomematicSwitch, AioHomematicValve])
    async def test_expires(self, hass: HomeAssistant, entity_class: type) -> None:
        """An on time nothing used within the hour does not shorten a later switch-on."""
        entity = _entity(entity_class, timer_on_time=60)
        entity.hass = hass
        await _maybe_await(entity.async_set_on_time(on_time=60))
        entity._data_point.set_timer_on_time.assert_called_once_with(on_time=60)

        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=59))
        entity._data_point.reset_timer_on_time.assert_not_called()

        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=61))
        entity._data_point.reset_timer_on_time.assert_called_once_with()

    async def test_renewed_on_time_starts_over(self, hass: HomeAssistant) -> None:
        """Only the latest on time counts, and removing the entity ends the wait."""
        switch = _entity(AioHomematicSwitch, timer_on_time=60)
        switch.hass = hass
        await switch.async_set_on_time(on_time=30)
        first = switch._cancel_staged_on_time
        await switch.async_set_on_time(on_time=60)
        assert switch._cancel_staged_on_time is not first

        switch._async_cancel_staged_on_time()
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=61))
        switch._data_point.reset_timer_on_time.assert_not_called()

    async def test_used_on_time_is_left_alone(self, hass: HomeAssistant) -> None:
        """A timer that started with a switch-on is not stopped."""
        switch = _entity(AioHomematicSwitch, timer_on_time=60)
        switch.hass = hass
        await switch.async_set_on_time(on_time=60)
        switch._data_point.timer_on_time = None

        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=61))

        switch._data_point.reset_timer_on_time.assert_not_called()


class TestShownValues:
    """Values the backend reports at the edge of what Home Assistant takes."""

    @pytest.mark.parametrize("entity_class", [AioHomematicText, AioHomematicSysvarText])
    def test_long_text(self, entity_class: type) -> None:
        """A text longer than a state can be is shown up to that length."""
        text = _entity(entity_class, is_valid=True, value="x" * 300)
        assert text.state == "x" * 255
        text._data_point.value = "short"
        assert text.state == "short"
        text._data_point.value = None
        assert text.state is None

    @pytest.mark.parametrize(
        ("limits", "expected"),
        [((-10, 0), (-10, 0)), ((0, 5), (0, 5)), ((None, None), (0, 100))],
    )
    def test_number_limit_of_zero(self, limits: tuple[int | None, int | None], expected: tuple[float, float]) -> None:
        """Zero is a limit; only a missing one leaves Home Assistant's own."""
        data_point = MagicMock(min=limits[0], max=limits[1], unit="K")
        with patch.object(AioHomematicGenericHubEntity, "__init__"):
            number = AioHomematicSysvarNumber(control_unit=MagicMock(), data_point=data_point)

        assert (number.native_min_value, number.native_max_value) == expected


class TestRecordedAttributes:
    """What the recorder leaves out."""

    @pytest.mark.parametrize("entity_class", [AioHomematicAlarmControlPanel, AioHomematicSysvarSensor])
    def test_nothing_the_backend_sends(self, entity_class: type) -> None:
        """Countdowns, blockers and message lists stay out, however many there are."""
        attributes = {"countdown_remaining_s": 12, "bypassed": ["a"], "message_4711": "x", "friendly_name": "Name"}
        unrecorded = entity_class._unrecorded_attributes
        assert MATCH_ALL in unrecorded
        event = MagicMock()
        event.data = {"new_state": MagicMock(attributes=attributes, state_info={"unrecorded_attributes": unrecorded})}
        recorded = StateAttributes.shared_attrs_bytes_from_event(event, None)
        assert recorded == b'{"friendly_name":"Name"}'


async def _maybe_await(result: Any) -> None:
    """Await the result of a method that is a coroutine in one platform and a callback in another."""
    if result is not None:
        await result
