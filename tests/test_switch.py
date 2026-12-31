"""Tests for switch entities of aiohomematic."""

from __future__ import annotations

import asyncio
from typing import cast
from unittest.mock import MagicMock

import pytest

from aiohomematic.model.custom import CustomDpSwitch
from aiohomematic.model.generic import DpSwitch
from aiohomematic.model.hub import SysvarDpSwitch
from custom_components.homematicip_local.switch import AioHomematicSwitch
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNKNOWN
from homeassistant.core import HomeAssistant

from tests import const, helper
from tests.helper import Factory

TEST_DEVICES: dict[str, str] = {
    "VCU2128127": "HmIP-BSM.json",
}

# pylint: disable=protected-access


class TestCeSwitch:
    """Tests for CeSwitch entity."""

    @pytest.mark.asyncio
    async def test_switch(self, factory_homegear: Factory) -> None:
        """Test CeSwitch."""
        entity_id = "switch.hmip_bsm_vcu2128127"
        entity_name = "HmIP-BSM_VCU2128127"

        hass, control = await factory_homegear.setup_environment(TEST_DEVICES)
        ha_state, data_point = helper.get_and_check_state(
            hass=hass, control=control, entity_id=entity_id, entity_name=entity_name
        )
        assert ha_state.state == STATE_UNKNOWN

        await control.central.event_coordinator.data_point_event(
            interface_id=const.INTERFACE_ID, channel_address="VCU2128127:4", parameter="STATE", value=1
        )
        await hass.async_block_till_done()
        # Give time for state machine to process the state update
        await asyncio.sleep(0.1)
        await hass.async_block_till_done()
        assert hass.states.get(entity_id).state == STATE_ON
        assert data_point.turn_on.call_count == 0
        await hass.services.async_call("switch", "turn_on", {"entity_id": entity_id}, blocking=True)
        assert data_point.turn_on.call_count == 1

        await control.central.event_coordinator.data_point_event(
            interface_id=const.INTERFACE_ID, channel_address="VCU2128127:4", parameter="STATE", value=0
        )
        await hass.async_block_till_done()
        # Give time for state machine to process the state update
        await asyncio.sleep(0.1)
        await hass.async_block_till_done()
        assert hass.states.get(entity_id).state == STATE_OFF
        assert data_point.turn_off.call_count == 0
        await hass.services.async_call("switch", "turn_off", {"entity_id": entity_id}, blocking=True)
        assert data_point.turn_off.call_count == 1


class TestSysvarDpSwitch:
    """Tests for SysvarDpSwitch entity."""

    @pytest.mark.asyncio
    async def test_hmsysvarswitch(self, factory_ccu: Factory) -> None:
        """Test SysvarDpSwitch."""
        entity_id = "switch.centraltest_sv_alarm_ext"
        entity_name = "CentralTest SV alarm ext"

        hass, control = await factory_ccu.setup_environment({})
        ha_state, _ = helper.get_and_check_state(
            hass=hass, control=control, entity_id=entity_id, entity_name=entity_name
        )
        data_point: SysvarDpSwitch = cast(
            SysvarDpSwitch, helper.get_data_point(control=control, entity_id=entity_id, hass=hass)
        )
        assert ha_state.state == STATE_OFF

        assert data_point.send_variable.call_count == 0
        await hass.services.async_call("switch", "turn_on", {"entity_id": entity_id}, blocking=True)
        assert data_point.send_variable.call_count == 1

        await hass.services.async_call("switch", "turn_off", {"entity_id": entity_id}, blocking=True)
        assert data_point.send_variable.call_count == 2


class TestSwitchSetOnTime:
    """Tests for the switch_set_on_time entity service (#1378)."""

    @pytest.mark.asyncio
    @pytest.mark.parametrize("dp_class", [CustomDpSwitch, DpSwitch])
    async def test_set_on_time_stages_on_time(
        self, hass: HomeAssistant, dp_class: type[CustomDpSwitch | DpSwitch]
    ) -> None:
        """Stage the on-time on custom and generic switches; the following turn_on sends it."""
        data_point = MagicMock(spec=dp_class)
        switch = object.__new__(AioHomematicSwitch)
        switch._data_point = data_point
        switch.hass = hass

        await switch.async_set_on_time(on_time=60.0)

        data_point.set_timer_on_time.assert_called_once_with(on_time=60.0)
        switch._async_cancel_staged_on_time()
