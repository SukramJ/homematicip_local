"""Tests for the state an entity shows while its data point has no valid value."""

from __future__ import annotations

import asyncio
from typing import Any
from unittest.mock import AsyncMock, MagicMock, PropertyMock, patch

import pytest
from pytest_homeassistant.common import mock_restore_cache

from aiohomematic.model.custom import (
    BaseCustomDpLock,
    BaseCustomDpSiren,
    CustomDpDimmer,
    CustomDpGarage,
    CustomDpIpIrrigationValve,
    CustomDpSwitch,
)
from aiohomematic.model.generic import DpBinarySensor, DpFloat, DpSensor
from custom_components.homematicip_local.binary_sensor import AioHomematicBinarySensor, AioHomematicSysvarBinarySensor
from custom_components.homematicip_local.climate import AioHomematicClimate
from custom_components.homematicip_local.const import HmEntityState
from custom_components.homematicip_local.cover import AioHomematicGarage
from custom_components.homematicip_local.generic_entity import ATTR_VALUE_STATE, AioHomematicGenericEntity
from custom_components.homematicip_local.light import ATTR_LAST_BRIGHTNESS, AioHomematicLight
from custom_components.homematicip_local.lock import AioHomematicLock
from custom_components.homematicip_local.number import AioHomematicActionNumber, AioHomematicNumber
from custom_components.homematicip_local.select import AioHomematicActionSelect
from custom_components.homematicip_local.sensor import AioHomematicSensor
from custom_components.homematicip_local.siren import AioHomematicSiren
from custom_components.homematicip_local.switch import (
    AioHomematicProgramSwitch,
    AioHomematicSwitch,
    AioHomematicSysvarSwitch,
)
from custom_components.homematicip_local.valve import AioHomematicValve
from homeassistant.components.climate.const import HVACMode
from homeassistant.components.lock import LockState
from homeassistant.const import STATE_CLOSED, STATE_OFF, STATE_ON, STATE_UNKNOWN
from homeassistant.core import State

from tests import const, helper
from tests.helper import Factory

# pylint: disable=protected-access

_LOCK_DEVICES: dict[str, str] = {"VCU9724704": "HmIP-DLD.json"}
_LOCK_ENTITY_ID = "lock.hmip_dld_vcu9724704"


def _entity[EntityT](entity_class: type[EntityT], *, spec: Any = None, **values: Any) -> EntityT:
    """Return an entity on a data point with the given values, without a control unit."""
    data_point = MagicMock(spec=spec)
    data_point.configure_mock(**{"additional_information": {}, "multiplier": 1.0, "unit": None, **values})
    entity = entity_class.__new__(entity_class)
    entity._data_point = data_point  # type: ignore[attr-defined]
    entity._static_state_attributes = {}  # type: ignore[attr-defined]
    entity._multiplier = 1.0  # type: ignore[attr-defined]
    return entity


async def _add(entity: Any, *, last_state: State | None) -> None:
    """Run the entity's own part of being added, with the given state of the previous run."""
    native_value = float(last_state.state) if last_state and last_state.state.isnumeric() else None
    last_data = MagicMock(native_value=native_value) if native_value is not None else None
    with (
        patch.object(AioHomematicGenericEntity, "async_added_to_hass", AsyncMock()),
        patch.object(type(entity), "async_get_last_state", AsyncMock(return_value=last_state)),
        patch.object(type(entity), "async_get_last_number_data", AsyncMock(return_value=last_data), create=True),
        patch.object(type(entity), "async_get_last_sensor_data", AsyncMock(return_value=last_data), create=True),
    ):
        await entity.async_added_to_hass()


def _update(entity: Any, **values: Any) -> None:
    """Change the data point and pass its update to the entity."""
    entity._data_point.configure_mock(**values)
    with patch.object(AioHomematicGenericEntity, "_async_data_point_updated"):
        entity._async_data_point_updated(event=MagicMock())


class TestLockAfterRestart:
    """The lock entity from the start of Home Assistant to a value that is lost again."""

    @pytest.mark.asyncio
    @pytest.mark.parametrize("stored", [LockState.LOCKED, LockState.UNLOCKED])
    async def test_restored_until_the_first_valid_value(
        self, factory_homegear: Factory, stored: LockState, hass: Any
    ) -> None:
        """The stored state is shown as it was, marked, and never comes back after a valid value."""
        mock_restore_cache(hass, (State(_LOCK_ENTITY_ID, stored),))
        with patch(
            "aiohomematic.model.custom.lock.CustomDpIpLock.is_valid", new_callable=PropertyMock, return_value=False
        ) as is_valid:
            _, control = await factory_homegear.setup_environment(_LOCK_DEVICES)
            state = hass.states.get(_LOCK_ENTITY_ID)
            assert state.state == stored
            assert state.attributes[ATTR_VALUE_STATE] == HmEntityState.RESTORED

            async def send(parameter: str, value: int) -> State:
                await control.central.event_coordinator.data_point_event(
                    interface_id=const.INTERFACE_ID, channel_address="VCU9724704:1", parameter=parameter, value=value
                )
                await hass.async_block_till_done()
                await asyncio.sleep(0.1)
                await hass.async_block_till_done()
                return hass.states.get(_LOCK_ENTITY_ID)

            is_valid.return_value = True
            assert (await send("LOCK_STATE", 1)).state == LockState.LOCKED
            assert (await send("LOCK_STATE", 2)).state == LockState.UNLOCKED

            is_valid.return_value = False
            state = await send("LOCK_STATE", 1)
            assert state.state == STATE_UNKNOWN
            assert state.attributes[ATTR_VALUE_STATE] == HmEntityState.NOT_VALID


class TestRestoredState:
    """The rule every restoring entity follows."""

    @pytest.mark.parametrize(
        ("entity_class", "spec", "prop", "stored", "restored", "valid", "shown"),
        [
            (AioHomematicBinarySensor, DpBinarySensor, "is_on", STATE_ON, True, {"value": False}, False),
            (AioHomematicGarage, CustomDpGarage, "is_closed", STATE_CLOSED, True, {"is_closed": False}, False),
            (AioHomematicLight, CustomDpDimmer, "is_on", STATE_ON, True, {"is_on": False}, False),
            (AioHomematicLock, BaseCustomDpLock, "is_locked", LockState.LOCKED, True, {"is_locked": False}, False),
            (AioHomematicNumber, DpFloat, "native_value", "7", 7.0, {"value": 3}, 3.0),
            (AioHomematicSensor, DpSensor, "native_value", "7", 7.0, {"value": 3, "hmtype": "FLOAT"}, 3),
            (AioHomematicSiren, BaseCustomDpSiren, "is_on", STATE_ON, True, {"is_on": False}, False),
            (AioHomematicSwitch, CustomDpSwitch, "is_on", STATE_ON, True, {"value": False}, False),
            (AioHomematicValve, CustomDpIpIrrigationValve, "is_closed", STATE_CLOSED, True, {"value": True}, False),
        ],
    )
    async def test_dropped_at_the_first_valid_value(
        self,
        entity_class: type,
        spec: type,
        prop: str,
        stored: str,
        restored: Any,
        valid: dict[str, Any],
        shown: Any,
    ) -> None:
        """Restored after the start, real once valid, unknown when the value is lost later."""
        entity = _entity(entity_class, spec=spec, is_valid=False, last_level=1.0)
        await _add(entity, last_state=State("domain.entity", stored))
        assert getattr(entity, prop) == restored
        assert entity.extra_state_attributes[ATTR_VALUE_STATE] == HmEntityState.RESTORED

        _update(entity, is_valid=False)
        assert getattr(entity, prop) == restored

        _update(entity, is_valid=True, state_uncertain=False, **valid)
        assert getattr(entity, prop) == shown
        assert entity.extra_state_attributes[ATTR_VALUE_STATE] == HmEntityState.VALID

        _update(entity, is_valid=False)
        assert getattr(entity, prop) is None
        assert entity.extra_state_attributes[ATTR_VALUE_STATE] == HmEntityState.NOT_VALID

    async def test_last_brightness_is_restored_for_a_light_that_is_valid_at_the_start(self) -> None:
        """The last brightness is not part of the state, so a known state does not replace it."""
        light = _entity(AioHomematicLight, is_valid=True, last_level=None)
        light._data_point.brightness_to_level.return_value = 0.5

        await _add(light, last_state=State("light.entity", STATE_ON, {ATTR_LAST_BRIGHTNESS: 128}))

        light._data_point.set_last_level.assert_called_once_with(value=0.5)

    async def test_not_kept_when_the_value_is_valid_at_the_start(self) -> None:
        """A value that is there from the start leaves nothing to fall back to."""
        sensor = _entity(AioHomematicBinarySensor, is_valid=True, value=False)
        await _add(sensor, last_state=State("binary_sensor.entity", STATE_ON))

        sensor._data_point.is_valid = False

        assert sensor.is_on is None


class TestNoValue:
    """A missing value is unknown, never one of the two states."""

    def test_binary_sensor_does_not_show_the_default(self) -> None:
        """Without a value and without a stored state a detector does not report all clear."""
        assert _entity(AioHomematicBinarySensor, is_valid=False, default=False).is_on is None

    def test_climate_does_not_show_an_unknown_mode_as_off(self) -> None:
        """A mode without a counterpart is not reported as switched off."""
        assert _entity(AioHomematicClimate, is_valid=True, mode="dry").hvac_mode is None
        assert _entity(AioHomematicClimate, is_valid=True, mode="off").hvac_mode is HVACMode.OFF

    @pytest.mark.parametrize(
        ("entity_class", "source", "prop"),
        [
            (AioHomematicLight, "is_on", "is_on"),
            (AioHomematicLock, "is_locked", "is_locked"),
            (AioHomematicProgramSwitch, "value", "is_on"),
            (AioHomematicSiren, "is_on", "is_on"),
            (AioHomematicSwitch, "value", "is_on"),
            (AioHomematicSysvarBinarySensor, "value", "is_on"),
            (AioHomematicSysvarSwitch, "value", "is_on"),
        ],
    )
    @pytest.mark.parametrize("value", [None, True, False])
    def test_value_is_passed_on(self, entity_class: type, source: str, prop: str, value: bool | None) -> None:
        """A valid data point without a value is unknown; true and false stay what they are."""
        entity = _entity(entity_class, **{"is_valid": True, source: value})

        assert getattr(entity, prop) is value

    @pytest.mark.parametrize(("value", "is_closed"), [(None, None), (True, False), (False, True)])
    def test_valve(self, value: bool | None, is_closed: bool | None) -> None:
        """An unknown valve is neither open nor closed."""
        assert _entity(AioHomematicValve, is_valid=True, value=value).is_closed is is_closed


class TestHubBinarySensor:
    """A hub binary sensor in Home Assistant."""

    @pytest.mark.asyncio
    async def test_without_a_value(self, factory_ccu: Factory) -> None:
        """The system variable that lost its value is unknown."""
        entity_id = "binary_sensor.centraltest_sv_logic"
        hass, control = await factory_ccu.setup_environment({})
        _, data_point = helper.get_and_check_state(
            hass=hass, control=control, entity_id=entity_id, entity_name="CentralTest SV logic"
        )
        assert hass.states.get(entity_id).state == STATE_OFF

        with patch.object(type(data_point), "value", new_callable=PropertyMock, return_value=None):
            hass.data["entity_components"]["binary_sensor"].get_entity(entity_id).async_write_ha_state()
            assert hass.states.get(entity_id).state == STATE_UNKNOWN


class TestActionValueWithoutStorage:
    """The value of an action number or select whose storage file is lost."""

    @pytest.mark.parametrize(
        ("entity_class", "default", "state", "value"),
        [
            (AioHomematicActionNumber, 1.0, "7.0", 7.0),
            (AioHomematicActionNumber, 1.0, STATE_UNKNOWN, 1.0),
            (AioHomematicActionSelect, "OFF", "blinking", "BLINKING"),
            (AioHomematicActionSelect, "OFF", STATE_UNKNOWN, "OFF"),
        ],
    )
    async def test_the_last_state_comes_before_the_default(
        self, entity_class: type, default: Any, state: str, value: Any
    ) -> None:
        """The state of the last run holds what the file held; commands read it from the data point."""
        entity = _entity(entity_class, is_valid=False, value=None, default=default)
        entity._restored_state = None
        entity._store = MagicMock(get_value=MagicMock(return_value=None))
        await _add(entity, last_state=State("number.x", state))
        assert entity._data_point.value == value
