"""Who may use the device services, and what a command does when it cannot be carried out."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any
from unittest.mock import AsyncMock, Mock

import probatio as vol
import pytest
from pytest_homeassistant.common import MockConfigEntry, MockUser

from aiohomematic.const import IDENTIFIER_SEPARATOR
from custom_components.homematicip_local.const import DOMAIN
from custom_components.homematicip_local.permissions import (
    CONF_NON_ADMIN_PERMISSIONS,
    SCOPE_DEVICE_CONFIG,
    SCOPE_SCHEDULE_EDIT,
)
from custom_components.homematicip_local.services import async_setup_services
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import device_registry as dr, entity_registry as er

LOCK = "VCU0000001"
LAMP = "VCU0000002"
PRIVATE = "VCU0000003"

TEACH_IN = "TEACH_IN_DRIVE_OPEN_DOOR_NEUTRAL_VERTICAL"


def _hm_device(address: str) -> Mock:
    """Return a device whose client accepts every command."""
    device = Mock()
    device.address = address
    device.name = address
    device.channels = {}
    device.client = Mock()
    device.client.set_value = AsyncMock(return_value={("dpk", 1)})
    device.client.put_paramset = AsyncMock(return_value={("dpk", 1)})
    device.client.get_value = AsyncMock(return_value=1)
    device.client.get_paramset = AsyncMock(return_value={"NUMERIC_PIN_CODE": "1234"})
    device.client.get_link_peers = AsyncMock(return_value=[])
    device.reload_device_config = AsyncMock()
    schedule = Mock()
    schedule.get_schedule = AsyncMock(return_value={})
    schedule.set_schedule = AsyncMock()
    schedule.copy_schedule = AsyncMock()
    schedule.copy_schedule_profile = AsyncMock()
    device.week_profile_data_point = schedule
    device.climate_week_profile_data_point = schedule
    return device


class Setup:
    """One loaded entry with its devices, registered in Home Assistant's registries."""

    def __init__(
        self,
        hass: HomeAssistant,
        *,
        entry_id: str,
        addresses: tuple[str, ...],
        scopes: tuple[str, ...] = (),
        without_entity: tuple[str, ...] = (),
        state: ConfigEntryState = ConfigEntryState.LOADED,
    ) -> None:
        """Create the entry, the devices and one entity for each device."""
        self.entry = MockConfigEntry(
            domain=DOMAIN, entry_id=entry_id, options={CONF_NON_ADMIN_PERMISSIONS: list(scopes)}, state=state
        )
        self.entry.add_to_hass(hass)
        self.devices: Mapping[str, Mock] = {address: _hm_device(address) for address in addresses}
        self.device_ids: dict[str, str] = {}
        self.entity_ids: dict[str, str] = {}
        for address in addresses:
            device = dr.async_get(hass).async_get_or_create(
                config_entry_id=entry_id,
                identifiers={(DOMAIN, f"{address}{IDENTIFIER_SEPARATOR}{entry_id}-HmIP-RF")},
            )
            self.device_ids[address] = device.id
            if address in without_entity:
                continue
            self.entity_ids[address] = (
                er.async_get(hass)
                .async_get_or_create(
                    "switch", DOMAIN, f"{entry_id}_{address}", config_entry=self.entry, device_id=device.id
                )
                .entity_id
            )
        if state is not ConfigEntryState.LOADED:
            return
        control = Mock()
        control.entry_id = entry_id
        control.central.name = entry_id
        control.central.device_coordinator.get_device = lambda *, address: self.devices.get(address)
        self.control = control
        self.entry.runtime_data = control


@pytest.fixture
async def setup(hass: HomeAssistant) -> Setup:
    """Return the services with one entry that grants no scope."""
    await async_setup_services(hass)
    return Setup(hass, entry_id="ccu_a", addresses=(LOCK, LAMP, PRIVATE), without_entity=(PRIVATE,))


@pytest.fixture
async def user(hass: HomeAssistant) -> MockUser:
    """Return a member of the default group "Users", who controls every entity."""
    group = await hass.auth.async_get_group("system-users")
    return MockUser(groups=[group]).add_to_hass(hass)


async def _call(
    hass: HomeAssistant, service: str, data: dict[str, Any], *, user: MockUser | None = None, response: bool = False
) -> Any:
    """Call a service as a user, or as an automation without one."""
    return await hass.services.async_call(
        DOMAIN,
        service,
        data,
        blocking=True,
        context=Context(user_id=user.id if user else None),
        return_response=response,
    )


def _set_value(parameter: str, value: Any, *, address: str = LOCK, **kwargs: Any) -> dict[str, Any]:
    """Return the data of a set_device_value call."""
    return {"device_address": address, "channel": 1, "parameter": parameter, "value": value, **kwargs}


def _put(paramset_key: str, values: dict[str, Any], **kwargs: Any) -> dict[str, Any]:
    """Return the data of a put_paramset call."""
    return {"device_address": LOCK, "channel": 1, "paramset_key": paramset_key, "paramset": values, **kwargs}


CONFIGURATION_VALUES = [
    ("ACCESS_AUTHORIZATION", "ENABLE"),
    ("CODE_COMMAND", "START_OF_LEARN"),
    ("CODE_ID", 1),
    ("ENTER_BOOTLOADER", True),
    ("INSTALL_MODE", True),
    ("PERMISSION_STATE", True),
    ("LOCK_TARGET_LEVEL", TEACH_IN),
    ("LOCK_TARGET_LEVEL", TEACH_IN.lower()),
    ("LOCK_TARGET_LEVEL", 3),
    ("LOCK_TARGET_LEVEL", 4.0),
    ("LOCK_TARGET_LEVEL", "5"),
    ("COMBINED_PARAMETER", "CODE_ID=1,code_command=1"),
    ("COMBINED_PARAMETER", "LOCK_TARGET_LEVEL=4"),
]
OPERATING_VALUES = [
    ("STATE", True),
    ("LEVEL", 0.5),
    ("LOCK_TARGET_LEVEL", "LOCKED"),
    ("LOCK_TARGET_LEVEL", "UNLOCKED"),
    ("LOCK_TARGET_LEVEL", "OPEN"),
    ("LOCK_TARGET_LEVEL", 0),
    ("LOCK_TARGET_LEVEL", 2),
    ("LOCK_TARGET_LEVEL", "LOAD_CALIBRATION_OPEN_DOOR"),
    ("COMBINED_PARAMETER", "L=50,L2=20"),
]


class TestMasterParamset:
    """The configuration of a device needs the device configuration permission."""

    async def test_a_user_with_the_scope_may_read_and_write(self, hass: HomeAssistant, user: MockUser) -> None:
        """The granted scope opens both directions."""
        await async_setup_services(hass)
        setup = Setup(hass, entry_id="ccu_a", addresses=(LOCK,), scopes=(SCOPE_DEVICE_CONFIG,))

        await _call(hass, "put_paramset", _put("MASTER", {"X": 1}), user=user)
        result = await _call(
            hass, "get_paramset", {"device_address": LOCK, "paramset_key": "MASTER"}, user=user, response=True
        )

        setup.devices[LOCK].client.put_paramset.assert_awaited_once()
        assert result == {"NUMERIC_PIN_CODE": "1234"}

    async def test_an_automation_may_read_and_write(self, hass: HomeAssistant, setup: Setup) -> None:
        """A call without a user passes."""
        await _call(hass, "put_paramset", _put("MASTER", {"X": 1}))
        assert await _call(hass, "get_paramset", {"device_address": LOCK, "paramset_key": "MASTER"}, response=True)
        setup.devices[LOCK].client.put_paramset.assert_awaited_once()

    async def test_reading_is_refused_without_the_scope(
        self, hass: HomeAssistant, setup: Setup, user: MockUser
    ) -> None:
        """The paramset can hold the code of a keypad."""
        with pytest.raises(Unauthorized):
            await _call(
                hass, "get_paramset", {"device_address": LOCK, "paramset_key": "MASTER"}, user=user, response=True
            )
        setup.devices[LOCK].client.get_paramset.assert_not_awaited()

    async def test_reading_values_stays_open(self, hass: HomeAssistant, setup: Setup, user: MockUser) -> None:
        """The state of a device is no configuration."""
        assert await _call(
            hass, "get_paramset", {"device_address": LOCK, "paramset_key": "VALUES"}, user=user, response=True
        )

    async def test_the_schedule_scope_is_not_enough(self, hass: HomeAssistant, user: MockUser) -> None:
        """One scope does not open another."""
        await async_setup_services(hass)
        setup = Setup(hass, entry_id="ccu_a", addresses=(LOCK,), scopes=(SCOPE_SCHEDULE_EDIT,))
        with pytest.raises(Unauthorized):
            await _call(hass, "put_paramset", _put("MASTER", {"X": 1}), user=user)
        setup.devices[LOCK].client.put_paramset.assert_not_awaited()

    async def test_writing_is_refused_without_the_scope(
        self, hass: HomeAssistant, setup: Setup, user: MockUser
    ) -> None:
        """Nothing reaches the device."""
        with pytest.raises(Unauthorized):
            await _call(hass, "put_paramset", _put("MASTER", {"X": 1}), user=user)
        setup.devices[LOCK].client.put_paramset.assert_not_awaited()


class TestConfigurationValues:
    """Access rights, codes, pairing, bootloader and teach-in are configuration, not operation."""

    @pytest.mark.parametrize(("parameter", "value"), CONFIGURATION_VALUES)
    async def test_automations_and_administrators_pass(
        self, hass: HomeAssistant, setup: Setup, hass_admin_user: MockUser, parameter: str, value: Any
    ) -> None:
        """Nothing changes for them."""
        await _call(hass, "set_device_value", _set_value(parameter, value))
        await _call(hass, "put_paramset", _put("VALUES", {parameter: value}), user=hass_admin_user)
        setup.devices[LOCK].client.set_value.assert_awaited_once()
        setup.devices[LOCK].client.put_paramset.assert_awaited_once()

    @pytest.mark.parametrize(("parameter", "value"), OPERATING_VALUES)
    async def test_operating_a_device_stays_open(
        self, hass: HomeAssistant, setup: Setup, user: MockUser, parameter: str, value: Any
    ) -> None:
        """Lock, unlock and open are for everybody who controls the device."""
        await _call(hass, "set_device_value", _set_value(parameter, value), user=user)
        await _call(hass, "put_paramset", _put("VALUES", {parameter: value}), user=user)
        setup.devices[LOCK].client.set_value.assert_awaited_once()
        setup.devices[LOCK].client.put_paramset.assert_awaited_once()

    @pytest.mark.parametrize(("parameter", "value"), CONFIGURATION_VALUES)
    async def test_put_paramset_is_refused(
        self, hass: HomeAssistant, setup: Setup, user: MockUser, parameter: str, value: Any
    ) -> None:
        """One such value among others is enough, however its name is written."""
        for name in (parameter, parameter.lower()):
            with pytest.raises(Unauthorized):
                await _call(hass, "put_paramset", _put("VALUES", {"LEVEL": 1, name: value}), user=user)
        setup.devices[LOCK].client.put_paramset.assert_not_awaited()

    @pytest.mark.parametrize(("parameter", "value"), CONFIGURATION_VALUES)
    async def test_set_device_value_is_refused(
        self, hass: HomeAssistant, setup: Setup, user: MockUser, parameter: str, value: Any
    ) -> None:
        """Nothing reaches the device."""
        with pytest.raises(Unauthorized):
            await _call(hass, "set_device_value", _set_value(parameter, value), user=user)
        setup.devices[LOCK].client.set_value.assert_not_awaited()

    async def test_the_type_conversion_happens_first(self, hass: HomeAssistant, setup: Setup, user: MockUser) -> None:
        """The value that is sent is the one that is checked."""
        with pytest.raises(Unauthorized):
            await _call(hass, "set_device_value", _set_value("LOCK_TARGET_LEVEL", "4", value_type="int"), user=user)


class TestTargetDevice:
    """A user needs a right on an entity of the device, not on any entity."""

    async def test_a_device_without_entities_is_left_to_administrators(
        self, hass: HomeAssistant, setup: Setup, user: MockUser, hass_admin_user: MockUser
    ) -> None:
        """There is no entity a right could be given on."""
        data = _set_value("STATE", True, address=PRIVATE)
        with pytest.raises(Unauthorized):
            await _call(hass, "set_device_value", data, user=user)
        await _call(hass, "set_device_value", data, user=hass_admin_user)
        await _call(hass, "set_device_value", data)
        assert setup.devices[PRIVATE].client.set_value.await_count == 2

    async def test_control_of_the_lamp_does_not_open_the_lock(
        self, hass: HomeAssistant, setup: Setup, user: MockUser
    ) -> None:
        """Every device service checks its own target."""
        user.mock_policy({"entities": {"entity_ids": {setup.entity_ids[LAMP]: {"read": True, "control": True}}}})
        await _call(hass, "set_device_value", _set_value("STATE", True, address=LAMP), user=user)
        setup.devices[LAMP].client.set_value.assert_awaited_once()

        lock = {"device_address": LOCK}
        for service, data, response in (
            ("set_device_value", _set_value("STATE", True), False),
            ("put_paramset", _put("VALUES", {"STATE": True}), False),
            ("get_device_value", {**lock, "channel": 1, "parameter": "STATE"}, True),
            ("get_paramset", {**lock, "paramset_key": "VALUES"}, True),
            ("get_link_peers", lock, True),
            ("get_schedule", lock, True),
            (
                "get_link_paramset",
                {"sender_channel_address": f"{LAMP}:1", "receiver_channel_address": f"{LOCK}:1"},
                True,
            ),
        ):
            with pytest.raises(Unauthorized):
                await _call(hass, service, data, user=user, response=response)
        client = setup.devices[LOCK].client
        for method in (client.set_value, client.put_paramset, client.get_value, client.get_paramset):
            method.assert_not_awaited()

    async def test_reading_needs_the_read_right_only(self, hass: HomeAssistant, setup: Setup, user: MockUser) -> None:
        """A user who may look at the lock reads its values but does not move it."""
        user.mock_policy(
            {
                "entities": {
                    "entity_ids": {
                        setup.entity_ids[LAMP]: {"read": True, "control": True},
                        setup.entity_ids[LOCK]: {"read": True},
                    }
                }
            }
        )
        data = {"device_address": LOCK, "channel": 1, "parameter": "STATE"}
        assert await _call(hass, "get_device_value", data, user=user, response=True) == {"result": 1}
        with pytest.raises(Unauthorized):
            await _call(hass, "set_device_value", _set_value("STATE", True), user=user)


class TestScheduleTargets:
    """A schedule is copied only where the user may edit schedules."""

    @pytest.mark.parametrize(
        ("service", "extra"),
        [("copy_schedule", {}), ("copy_schedule_profile", {"source_profile": "P1", "target_profile": "P1"})],
    )
    async def test_the_target_entry_decides_as_well(
        self, hass: HomeAssistant, user: MockUser, service: str, extra: dict[str, Any]
    ) -> None:
        """The scope on the entry of the source does not reach another entry."""
        await async_setup_services(hass)
        source = Setup(hass, entry_id="ccu_a", addresses=(LOCK, LAMP), scopes=(SCOPE_SCHEDULE_EDIT,))
        other = Setup(hass, entry_id="ccu_b", addresses=(PRIVATE,))
        copy = getattr(source.devices[LOCK].climate_week_profile_data_point, service)
        data = {"device_id": source.device_ids[LOCK], **extra}

        with pytest.raises(Unauthorized):
            await _call(hass, service, {**data, "target_device_id": other.device_ids[PRIVATE]}, user=user)
        copy.assert_not_awaited()

        await _call(hass, service, {**data, "target_device_id": source.device_ids[LAMP]}, user=user)
        copy.assert_awaited_once()


class TestSeveralEntries:
    """A device id leads to the entry it belongs to, and an entry that is down harms no other."""

    async def test_a_device_id_selects_its_own_entry(self, hass: HomeAssistant, setup: Setup) -> None:
        """Two systems can know a device by the same address."""
        second = Setup(hass, entry_id="ccu_b", addresses=(LOCK,))
        await _call(
            hass,
            "set_device_value",
            {"device_id": second.device_ids[LOCK], "channel": 1, "parameter": "STATE", "value": True},
        )
        second.devices[LOCK].client.set_value.assert_awaited_once()
        setup.devices[LOCK].client.set_value.assert_not_awaited()

    async def test_an_entry_that_is_not_loaded_is_named(self, hass: HomeAssistant, setup: Setup) -> None:
        """A call for the system that is down says so."""
        Setup(hass, entry_id="ccu_down", addresses=(), state=ConfigEntryState.SETUP_RETRY)
        with pytest.raises(HomeAssistantError) as exc_info:
            await _call(hass, "set_variable_value", {"entry_id": "ccu_down", "name": "x", "value": 1})
        assert exc_info.value.translation_key == "entry_not_loaded"

    async def test_an_entry_that_is_not_loaded_is_passed_over(self, hass: HomeAssistant) -> None:
        """The device of the running system stays usable."""
        await async_setup_services(hass)
        Setup(hass, entry_id="ccu_down", addresses=(), state=ConfigEntryState.SETUP_RETRY)
        setup = Setup(hass, entry_id="ccu_a", addresses=(LOCK,))
        await _call(hass, "set_device_value", _set_value("STATE", True))
        setup.devices[LOCK].client.set_value.assert_awaited_once()


class TestRepetition:
    """A command that opens something is sent once."""

    @pytest.mark.parametrize("retry", [True, False])
    async def test_the_caller_decides(self, hass: HomeAssistant, setup: Setup, retry: bool) -> None:
        """An explicit value wins."""
        await _call(hass, "set_device_value", _set_value("LOCK_TARGET_LEVEL", "OPEN", retry=retry))
        await _call(hass, "put_paramset", _put("VALUES", {"PRESS_SHORT": True}, retry=retry))
        client = setup.devices[LOCK].client
        assert client.set_value.await_args.kwargs["retry"] is retry
        assert client.put_paramset.await_args.kwargs["retry"] is retry

    async def test_the_configuration_is_repeated(self, hass: HomeAssistant, setup: Setup) -> None:
        """A name of the MASTER paramset never opens anything."""
        await _call(hass, "put_paramset", _put("MASTER", {"OPEN": True}))
        assert setup.devices[LOCK].client.put_paramset.await_args.kwargs["retry"] is True

    @pytest.mark.parametrize(
        ("parameter", "value", "retry"),
        [
            ("LOCK_TARGET_LEVEL", "OPEN", False),
            ("LOCK_TARGET_LEVEL", 2, False),
            ("LOCK_TARGET_LEVEL", "LOCKED", True),
            ("LOCK_TARGET_LEVEL", "UNLOCKED", False),
            ("DOOR_COMMAND", "OPEN", False),
            ("DOOR_COMMAND", "PARTIAL_OPEN", False),
            ("DOOR_COMMAND", 1, False),
            ("DOOR_COMMAND", "CLOSE", True),
            ("OPEN", True, False),
            ("PRESS", True, False),
            ("PRESS_LONG", True, False),
            ("PRESS_SHORT", True, False),
            ("LEVEL", 0.5, True),
            ("STATE", True, True),
        ],
    )
    async def test_the_default_depends_on_the_command(
        self, hass: HomeAssistant, setup: Setup, parameter: str, value: Any, retry: bool
    ) -> None:
        """Everything else is repeated as before."""
        await _call(hass, "set_device_value", _set_value(parameter, value))
        await _call(hass, "put_paramset", _put("VALUES", {parameter: value}))
        client = setup.devices[LOCK].client
        assert client.set_value.await_args.kwargs["retry"] is retry
        assert client.put_paramset.await_args.kwargs["retry"] is retry

    @pytest.mark.parametrize(("value", "retry"), [(True, False), ("true", False), (1, False), (False, True), (0, True)])
    async def test_unlocking_a_keymatic_is_sent_once(
        self, hass: HomeAssistant, setup: Setup, value: Any, retry: bool
    ) -> None:
        """The state of a KeyMatic is a lock, the state of any other channel a switch."""
        setup.devices[LOCK].channels = {f"{LOCK}:1": Mock(type_name="KEYMATIC")}
        await _call(hass, "set_device_value", _set_value("STATE", value))
        await _call(hass, "put_paramset", _put("VALUES", {"STATE": value}))
        client = setup.devices[LOCK].client
        assert client.set_value.await_args.kwargs["retry"] is retry
        assert client.put_paramset.await_args.kwargs["retry"] is retry


class TestReplacedCommand:
    """A command for a lock or a garage door that was not carried out is an error."""

    async def test_a_client_that_reports_nothing_raises_nothing(self, hass: HomeAssistant, setup: Setup) -> None:
        """The openccu-loom client returns None for every command."""
        setup.devices[LOCK].client.set_value.return_value = None
        await _call(hass, "set_device_value", _set_value("LOCK_TARGET_LEVEL", "LOCKED"))

    async def test_a_lamp_is_not_reported(self, hass: HomeAssistant, setup: Setup) -> None:
        """For a lamp the newer command is what the user wants."""
        client = setup.devices[LOCK].client
        client.set_value.return_value = client.put_paramset.return_value = set()
        await _call(hass, "set_device_value", _set_value("LEVEL", 0.5))
        await _call(hass, "set_device_value", _set_value("STATE", True))
        await _call(hass, "put_paramset", _put("VALUES", {"LEVEL": 0.5}))
        await _call(hass, "put_paramset", _put("MASTER", {"OPEN": True}))

    @pytest.mark.parametrize(
        ("parameter", "value"), [("LOCK_TARGET_LEVEL", "LOCKED"), ("DOOR_COMMAND", "CLOSE"), ("OPEN", True)]
    )
    async def test_locks_and_doors_raise(self, hass: HomeAssistant, setup: Setup, parameter: str, value: Any) -> None:
        """Both services report it."""
        client = setup.devices[LOCK].client
        client.set_value.return_value = client.put_paramset.return_value = set()
        for service, data in (
            ("set_device_value", _set_value(parameter, value)),
            ("put_paramset", _put("VALUES", {parameter: value})),
        ):
            with pytest.raises(HomeAssistantError) as exc_info:
                await _call(hass, service, data)
            assert exc_info.value.translation_key == "command_replaced"

    async def test_the_state_of_a_lock_channel_raises(self, hass: HomeAssistant, setup: Setup) -> None:
        """A BidCos lock is moved through STATE, which other channels use for a switch."""
        setup.devices[LOCK].channels = {f"{LOCK}:1": Mock(type_name="KEYMATIC")}
        setup.devices[LOCK].client.set_value.return_value = set()
        with pytest.raises(HomeAssistantError):
            await _call(hass, "set_device_value", _set_value("STATE", True))


class TestSystemVariables:
    """The services know the variables Home Assistant knows."""

    @pytest.fixture
    def hub(self, setup: Setup) -> Mock:
        """Return a hub with one variable and one program of another name."""
        hub = setup.control.central.hub_coordinator
        hub.get_hub_data_points.return_value = (
            Mock(spec=["vid", "legacy_name"], vid="1", legacy_name="Presence"),
            Mock(spec=["pid", "legacy_name"], pid="2", legacy_name="Night program"),
        )
        hub.get_system_variable = AsyncMock(return_value=True)
        hub.set_system_variable = AsyncMock()
        return hub

    async def test_a_client_that_answers_at_once(self, hass: HomeAssistant, hub: Mock) -> None:
        """The openccu-loom client returns the value without a round trip."""
        hub.get_system_variable = Mock(return_value=21.5)
        result = await _call(hass, "get_variable_value", {"entry_id": "ccu_a", "name": "Presence"}, response=True)
        assert result == {"result": 21.5}

    async def test_known_variables_stay_usable(self, hass: HomeAssistant, hub: Mock, user: MockUser) -> None:
        """Reading and writing are open as before."""
        data = {"entry_id": "ccu_a", "name": "Presence"}
        assert await _call(hass, "get_variable_value", data, user=user, response=True) == {"result": True}
        await _call(hass, "set_variable_value", {**data, "value": False}, user=user)
        hub.set_system_variable.assert_awaited_once_with(legacy_name="Presence", value=False)

    @pytest.mark.parametrize("name", ["Unknown", "Night program"])
    async def test_unknown_variables_raise(self, hass: HomeAssistant, hub: Mock, name: str) -> None:
        """The CCU is not asked for them."""
        data = {"entry_id": "ccu_a", "name": name}
        for service, extra, response in (("get_variable_value", {}, True), ("set_variable_value", {"value": 1}, False)):
            with pytest.raises(HomeAssistantError) as exc_info:
                await _call(hass, service, {**data, **extra}, response=response)
            assert exc_info.value.translation_key == "unknown_system_variable"
        hub.get_system_variable.assert_not_awaited()
        hub.set_system_variable.assert_not_awaited()


class TestBounds:
    """Values outside of what a device can use are refused by the schema."""

    @pytest.mark.parametrize("temperature", [float("inf"), float("nan"), -1, 101, "warm"])
    async def test_a_base_temperature_is_a_temperature(
        self, hass: HomeAssistant, setup: Setup, temperature: Any
    ) -> None:
        """Neither endless nor hotter than boiling."""
        with pytest.raises(vol.Invalid):
            await _call(
                hass,
                "set_schedule_weekday",
                {
                    "device_address": LOCK,
                    "profile": "P1",
                    "weekday": "MONDAY",
                    "base_temperature": temperature,
                    "simple_weekday_list": [],
                },
            )

    async def test_a_display_text_has_a_length(self, hass: HomeAssistant, setup: Setup) -> None:
        """The text is stored, so it cannot grow without limit."""
        with pytest.raises(vol.Invalid):
            await _call(hass, "send_text_display", {"entity_id": "notify.any", "text": "x" * 1001})

    @pytest.mark.parametrize("service", ["play_sound", "set_sound_led"])
    @pytest.mark.parametrize("field", ["on_time", "ramp_time"])
    @pytest.mark.parametrize("value", [float("inf"), float("nan"), 86401, -1])
    async def test_a_duration_ends_after_a_day(
        self, hass: HomeAssistant, setup: Setup, service: str, field: str, value: float
    ) -> None:
        """The limit is the one of the action form."""
        with pytest.raises(vol.Invalid):
            await _call(hass, service, {"entity_id": "siren.any", field: value})
        await _call(hass, service, {"entity_id": "siren.any", field: 86400})

    @pytest.mark.parametrize("parameter", ["A B", "STATE;", "", "X" * 65, "ÄNDERN"])
    @pytest.mark.parametrize("service", ["set_device_value", "get_device_value"])
    async def test_a_parameter_name_is_plain(
        self, hass: HomeAssistant, setup: Setup, service: str, parameter: str
    ) -> None:
        """Letters, digits and underscores, 64 at most."""
        data = {"device_address": LOCK, "channel": 1, "parameter": parameter}
        if service == "set_device_value":
            data["value"] = 1
        with pytest.raises(vol.Invalid):
            await _call(hass, service, data, response=service == "get_device_value")

    @pytest.mark.parametrize("seconds", [0, 601, 10**9])
    async def test_a_recording_ends(self, hass: HomeAssistant, setup: Setup, seconds: int) -> None:
        """A session is recorded for ten minutes at most."""
        with pytest.raises(vol.Invalid):
            await _call(hass, "record_session", {"entry_id": "ccu_a", "on_time": seconds, "randomize_output": True})
