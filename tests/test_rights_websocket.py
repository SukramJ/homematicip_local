"""Who may send the panel's WebSocket commands, and what the panel keeps between them."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, Mock, patch

import pytest
from pytest_homeassistant.common import MockConfigEntry, MockUser

from custom_components.homematicip_local.const import BACKEND_CCU, CONF_BACKEND, DOMAIN
from custom_components.homematicip_local.permissions import (
    CONF_NON_ADMIN_PERMISSIONS,
    SCOPE_DEVICE_CONFIG,
    SCOPE_DEVICE_LINKS,
    SCOPE_SCHEDULE_EDIT,
)
from custom_components.homematicip_local.repairs import REPAIR_CALLBACKS
from custom_components.homematicip_local.websocket_api import (
    HISTORY_STORE_KEY,
    MAX_UNDO_STEPS,
    SESSIONS_KEY,
    async_discard_sessions,
    async_register_websocket_commands,
)
from homeassistant.components.websocket_api.const import DOMAIN as WS_DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

ENTRY_ID = "ccu"
CHANNEL = "VCU0000001:1"
PEER = "VCU0000002:1"

LINK = {"interface_id": "i", "sender_channel_address": PEER, "receiver_channel_address": CHANNEL}
PARAMSET = {"interface_id": "i", "channel_address": CHANNEL}

# Command, its other fields, the scope that opens it (None: administrators only).
RESTRICTED: list[tuple[str, dict[str, Any], str | None]] = [
    ("config/get_form_schema", PARAMSET, SCOPE_DEVICE_CONFIG),
    ("config/export_paramset", PARAMSET, SCOPE_DEVICE_CONFIG),
    ("config/get_change_history", {}, SCOPE_DEVICE_CONFIG),
    ("config/list_device_links", {"interface_id": "i", "device_address": "VCU0000001"}, SCOPE_DEVICE_LINKS),
    ("config/get_link_form_schema", LINK, SCOPE_DEVICE_LINKS),
    ("config/get_link_profiles", LINK, SCOPE_DEVICE_LINKS),
    ("config/get_linkable_channels", {**PARAMSET, "role": "sender"}, SCOPE_DEVICE_LINKS),
    ("config/list_schedule_devices", {}, SCOPE_SCHEDULE_EDIT),
    ("integration/get_command_throttle_stats", {}, None),
    ("integration/get_feature_overview", {}, None),
    ("ccu/get_system_information", {}, None),
    ("ccu/get_install_mode_status", {}, None),
    ("ccu/get_inbox_devices", {}, None),
    ("ccu/get_signal_quality", {}, None),
    ("ccu/get_firmware_overview", {}, None),
]
# What the dashboard cards send, and the user's own rights.
OPEN: list[tuple[str, dict[str, Any]]] = [
    ("config/list_devices", {}),
    ("config/get_climate_schedule", {"device_address": "VCU0000001"}),
    ("config/get_device_schedule", {"device_address": "VCU0000001"}),
    ("config/get_user_permissions", {}),
    ("integration/get_system_health", {}),
    ("integration/get_device_statistics", {}),
    ("integration/get_incidents", {}),
    ("ccu/get_service_messages", {}),
    ("ccu/get_alarm_messages", {}),
]
LINK_COMMANDS: list[tuple[str, dict[str, Any]]] = [
    ("config/get_link_form_schema", {}),
    ("config/get_link_profiles", {}),
    ("config/put_link_paramset", {"values": {"X": 1}}),
    ("config/add_link", {}),
    ("config/remove_link", {}),
    ("config/test_link_profile", {"profile_id": 1}),
]


@pytest.fixture
def entry(hass: HomeAssistant) -> MockConfigEntry:
    """Return a loaded entry with a mocked control unit, its commands registered."""
    async_register_websocket_commands(hass)
    return _add_entry(hass)


def _add_entry(hass: HomeAssistant, *, entry_id: str = ENTRY_ID, scopes: tuple[str, ...] = ()) -> MockConfigEntry:
    """Add an entry with one device."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        entry_id=entry_id,
        data={CONF_BACKEND: BACKEND_CCU},
        options={CONF_NON_ADMIN_PERMISSIONS: list(scopes)},
        state=ConfigEntryState.LOADED,
    )
    entry.add_to_hass(hass)
    control = Mock()
    facade = control.central.configuration
    facade.get_paramset = AsyncMock(return_value={"NUMERIC_PIN_CODE": "1234", "MODE": "OFF", "TIME": 1})
    facade.get_paramset_description = Mock(
        return_value={
            "NUMERIC_PIN_CODE": {"TYPE": "STRING", "OPERATIONS": 3},
            "MODE": {"TYPE": "ENUM", "OPERATIONS": 3, "VALUE_LIST": ["OFF", "ON"]},
            "TIME": {"TYPE": "INTEGER", "OPERATIONS": 3, "MIN": 0, "MAX": 5000},
        }
    )
    facade.get_link_paramset_description = AsyncMock(return_value={"MODE": {"TYPE": "ENUM"}})
    facade.put_paramset = AsyncMock(return_value=SimpleNamespace(success=True, validated=True, validation_errors={}))
    device = Mock(address="VCU0000001", model="HmIP-WKP")
    device.name = "Keypad"
    device.client.get_paramset = AsyncMock(return_value={"MODE": "OFF", "TIME": 1})
    device.client.put_paramset = AsyncMock()
    control.central.device_coordinator.get_device = Mock(return_value=device)
    entry.runtime_data = control
    return entry


async def _send(client: Any, command: str, *, entry_id: str = ENTRY_ID, **fields: Any) -> dict[str, Any]:
    """Send a command and return the response."""
    await client.send_json_auto_id({"type": f"homematicip_local/{command}", "entry_id": entry_id, **fields})
    response: dict[str, Any] = await client.receive_json()
    return response


def _handle(hass: HomeAssistant, command: str, *, user: MockUser, **fields: Any) -> Mock:
    """Hand a command to its handler without waiting for the answer; return the connection."""
    handler, schema = hass.data[WS_DOMAIN][f"homematicip_local/{command}"]
    connection = Mock(user=user)
    message = {"id": 1, "type": f"homematicip_local/{command}", "entry_id": ENTRY_ID, **fields}
    with patch("homeassistant.core.HomeAssistant.async_create_background_task") as create_task:
        handler(hass, connection, schema(message))
    connection.started = create_task.called
    for call in create_task.call_args_list:
        call.args[0].close()
    return connection


class TestWhoMaySend:
    """The panel's commands need the permission of the area they belong to."""

    async def test_an_entry_of_another_integration(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        """Its runtime data is something else."""
        async_register_websocket_commands(hass)
        other = MockConfigEntry(domain="other", entry_id="other")
        other.runtime_data = "something else"
        other.add_to_hass(hass)
        response = await _send(await hass_ws_client(hass), "config/list_devices", entry_id="other")
        assert response["error"]["code"] == "not_found"

    async def test_an_incident_without_its_context(
        self,
        hass: HomeAssistant,
        hass_ws_client: Any,
        hass_read_only_access_token: str,
        entry: MockConfigEntry,
    ) -> None:
        """The card shows what happened and when; the context is for administrators."""
        public = {
            "incident_id": "1",
            "timestamp": "2026-12-31",
            "type": "t",
            "severity": "s",
            "interface_id": "i",
            "message": "m",
        }
        incident = {**public, "context": {"url": "http://ccu"}, "journal_excerpt": [{"a": 1}]}
        store = entry.runtime_data.central.cache_coordinator.incident_store
        store.get_recent_incidents = AsyncMock(return_value=[incident])
        store.get_diagnostics = AsyncMock(return_value={"total_incidents": 1})

        admin = await _send(await hass_ws_client(hass), "integration/get_incidents")
        reader = await _send(
            await hass_ws_client(hass, access_token=hass_read_only_access_token), "integration/get_incidents"
        )
        assert admin["result"]["incidents"] == [incident]
        assert reader["result"]["incidents"] == [public]
        assert reader["result"]["summary"]["total_incidents"] == 1

    @pytest.mark.usefixtures("entry")
    @pytest.mark.parametrize(("command", "fields"), OPEN)
    async def test_the_cards_stay_open(
        self, hass: HomeAssistant, hass_read_only_user: MockUser, command: str, fields: dict[str, Any]
    ) -> None:
        """A dashboard works for every user."""
        connection = _handle(hass, command, user=hass_read_only_user, **fields)
        assert connection.started
        connection.send_error.assert_not_called()

    @pytest.mark.usefixtures("entry")
    @pytest.mark.parametrize(("command", "fields", "scope"), RESTRICTED)
    async def test_the_others_are_refused(
        self,
        hass: HomeAssistant,
        hass_read_only_user: MockUser,
        hass_admin_user: MockUser,
        command: str,
        fields: dict[str, Any],
        scope: str | None,
    ) -> None:
        """The code of the refusal is the one the frontend reads."""
        connection = _handle(hass, command, user=hass_read_only_user, **fields)
        assert not connection.started
        assert connection.send_error.call_args.args[1] == "unauthorized"

        assert _handle(hass, command, user=hass_admin_user, **fields).started

    @pytest.mark.parametrize(("command", "fields", "scope"), RESTRICTED)
    async def test_the_scope_opens_them(
        self,
        hass: HomeAssistant,
        hass_read_only_user: MockUser,
        command: str,
        fields: dict[str, Any],
        scope: str | None,
    ) -> None:
        """Only the scope of the command counts."""
        async_register_websocket_commands(hass)
        scopes = (SCOPE_DEVICE_CONFIG, SCOPE_DEVICE_LINKS, SCOPE_SCHEDULE_EDIT)
        entry = _add_entry(hass, scopes=tuple(other for other in scopes if other != scope))
        assert not _handle(hass, command, user=hass_read_only_user, **fields).started
        hass.config_entries.async_update_entry(entry, options={CONF_NON_ADMIN_PERMISSIONS: list(scopes)})
        assert _handle(hass, command, user=hass_read_only_user, **fields).started is (scope is not None)


@pytest.mark.usefixtures("entry")
class TestWhatACommandTakes:
    """The schemas refuse what no form sends."""

    @pytest.mark.parametrize(("command", "fields"), LINK_COMMANDS)
    @pytest.mark.parametrize("side", ["sender_channel_address", "receiver_channel_address"])
    async def test_a_link_joins_two_channels(
        self, hass: HomeAssistant, hass_ws_client: Any, command: str, fields: dict[str, Any], side: str
    ) -> None:
        """The name of a paramset is no channel."""
        client = await hass_ws_client(hass)
        for address in ("MASTER", "VALUES", "VCU0000001"):
            message = {**LINK, **fields, side: address}
            if command in ("config/add_link", "config/remove_link"):
                del message["interface_id"]
            assert (await _send(client, command, **message))["error"]["code"] == "invalid_format"

    async def test_a_parameter_name_is_plain(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        """Letters of both cases, digits and underscores."""
        client = await hass_ws_client(hass)
        for name in ("A B", "", "X" * 65):
            for command, fields in (
                ("config/session_set", {"channel_address": CHANNEL, "parameter": name, "value": 1}),
                ("config/determine_parameter", {**PARAMSET, "parameter_id": name}),
            ):
                assert (await _send(client, command, **fields))["error"]["code"] == "invalid_format"
        response = await _send(
            client, "config/session_set", channel_address=CHANNEL, parameter="TemperatureOffset", value=1
        )
        assert response["error"]["code"] == "session_not_found"

    @pytest.mark.parametrize("temperature", ["inf", "nan", -1, 101])
    async def test_a_temperature_is_finite(self, hass: HomeAssistant, hass_ws_client: Any, temperature: Any) -> None:
        """The same limits as in the action."""
        response = await _send(
            await hass_ws_client(hass),
            "config/set_climate_schedule_weekday",
            device_address="VCU0000001",
            profile="P1",
            weekday="MONDAY",
            base_temperature=temperature,
            simple_weekday_list=[],
        )
        assert response["error"]["code"] == "invalid_format"

    async def test_a_write_is_always_validated(
        self, hass: HomeAssistant, hass_ws_client: Any, entry: MockConfigEntry
    ) -> None:
        """The panel sends the option, and only with the one value it can have."""
        client = await hass_ws_client(hass)
        put = entry.runtime_data.central.configuration.put_paramset
        response = await _send(client, "config/put_paramset", **PARAMSET, values={"TIME": 2}, validate=False)
        assert response["error"]["code"] == "invalid_format"
        put.assert_not_awaited()
        for fields in ({}, {"validate": True}):
            assert (await _send(client, "config/put_paramset", **PARAMSET, values={"TIME": 2}, **fields))["success"]
            assert put.await_args.kwargs["validate"] is True


@pytest.mark.usefixtures("entry")
class TestSessions:
    """An editing session belongs to one user and ends with the entry."""

    async def test_the_entry_ends_its_sessions(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        """Those of another entry stay."""
        _add_entry(hass, entry_id="other")
        client = await hass_ws_client(hass)
        for entry_id in (ENTRY_ID, "other"):
            assert (await _send(client, "config/session_open", entry_id=entry_id, **PARAMSET))["success"]
        async_discard_sessions(hass=hass, entry_id=ENTRY_ID)
        assert {key[0] for key in hass.data[SESSIONS_KEY]} == {"other"}

    async def test_the_steps_back_are_limited(self, hass: HomeAssistant, hass_ws_client: Any) -> None:
        """The newest steps stay."""
        client = await hass_ws_client(hass)
        await _send(client, "config/session_open", **PARAMSET)
        with patch("custom_components.homematicip_local.websocket_api.MAX_UNDO_STEPS", 3):
            for value in range(10, 20):
                await _send(client, "config/session_set", channel_address=CHANNEL, parameter="TIME", value=value)
        performed = [
            (await _send(client, "config/session_undo", channel_address=CHANNEL))["result"]["performed"]
            for _ in range(4)
        ]
        assert performed == [True, True, True, False]
        (session,) = hass.data[SESSIONS_KEY].values()
        assert session.get_current_value(parameter="TIME") == 16
        assert MAX_UNDO_STEPS >= 1000

    async def test_two_users_edit_apart(
        self,
        hass: HomeAssistant,
        hass_ws_client: Any,
        hass_read_only_access_token: str,
        entry: MockConfigEntry,
    ) -> None:
        """Nobody saves what somebody else has typed."""
        hass.config_entries.async_update_entry(entry, options={CONF_NON_ADMIN_PERMISSIONS: [SCOPE_DEVICE_CONFIG]})
        first = await hass_ws_client(hass)
        second = await hass_ws_client(hass, access_token=hass_read_only_access_token)
        for client in (first, second):
            await _send(client, "config/session_open", **PARAMSET)
        await _send(first, "config/session_set", channel_address=CHANNEL, parameter="TIME", value=7)

        response = await _send(second, "config/session_save", **PARAMSET)
        assert response["result"]["changes_applied"] == 0
        entry.runtime_data.central.configuration.put_paramset.assert_not_awaited()

        response = await _send(first, "config/session_save", **PARAMSET)
        assert response["result"]["changes_applied"] == 1


@pytest.mark.usefixtures("entry")
class TestChangeHistory:
    """The history says that a text was changed, not what it is."""

    CHANGED = {
        "NUMERIC_PIN_CODE": {"old": "***", "new": "***"},
        "MODE": {"old": "OFF", "new": "ON"},
        "TIME": {"old": 1, "new": 2},
    }

    @pytest.mark.parametrize("writer", ["put_paramset", "session_save", "import_paramset"])
    async def test_a_code_is_hidden(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_storage: dict[str, Any], writer: str
    ) -> None:
        """The name of an option stays readable."""
        client = await hass_ws_client(hass)
        values = {"NUMERIC_PIN_CODE": "9876", "MODE": "ON", "TIME": 2}
        fields: dict[str, Any] = {}
        if writer == "put_paramset":
            fields = {"values": values}
        elif writer == "session_save":
            await _send(client, "config/session_open", **PARAMSET)
            for name, value in values.items():
                await _send(client, "config/session_set", channel_address=CHANNEL, parameter=name, value=value)
        else:
            imported = SimpleNamespace(values=values, paramset_key="MASTER", model="", exported_at="")
            fields = {"json_data": "{}"}
            with patch("custom_components.homematicip_local.websocket_api.import_configuration", return_value=imported):
                assert (await _send(client, f"config/{writer}", **PARAMSET, **fields))["result"]["success"]
        if writer != "import_paramset":
            assert (await _send(client, f"config/{writer}", **PARAMSET, **fields))["result"]["success"]

        history = await _send(client, "config/get_change_history")
        assert [entry["changes"] for entry in history["result"]["entries"]] == [self.CHANGED]
        # Without the timestamp, whose digits can contain either code by chance.
        stored = str([{**item, "timestamp": ""} for item in hass_storage[HISTORY_STORE_KEY]["data"]])
        assert "9876" not in stored
        assert "1234" not in stored

    async def test_a_tested_link_profile_is_recorded(
        self, hass: HomeAssistant, hass_ws_client: Any, entry: MockConfigEntry
    ) -> None:
        """The test writes the values, so it is a change like any other."""
        profile = SimpleNamespace(id=1, fixed_params={"MODE": "ON"}, default_values={"TIME": 5})
        client = await hass_ws_client(hass)
        with patch("custom_components.homematicip_local.websocket_api._get_profile_store") as store:
            store.return_value.get_profiles = AsyncMock(return_value=[profile])
            assert (await _send(client, "config/test_link_profile", **LINK, profile_id=1))["success"]

        (recorded,) = (await _send(client, "config/get_change_history"))["result"]["entries"]
        assert recorded["channel_address"] == f"{PEER} -> {CHANNEL}"
        assert recorded["paramset_key"] == "LINK"
        assert recorded["changes"] == {"MODE": {"old": "OFF", "new": "ON"}, "TIME": {"old": 1, "new": 5}}

    async def test_old_entries_are_hidden_once(
        self, hass: HomeAssistant, hass_ws_client: Any, hass_storage: dict[str, Any]
    ) -> None:
        """An entry of an earlier version does not say which text is a code."""
        old = {
            "timestamp": "2026-01-01",
            "entry_id": ENTRY_ID,
            "interface_id": "i",
            "channel_address": CHANNEL,
            "device_name": "Keypad",
            "device_model": "HmIP-WKP",
            "paramset_key": "MASTER",
            "source": "manual",
            "changes": {
                "NUMERIC_PIN_CODE": {"old": None, "new": "1234"},
                "MODE": {"old": "OFF", "new": "ON"},
                "TIME": {"old": 1, "new": 2},
                "ACTIVE": {"old": False, "new": True},
            },
        }
        hass_storage[HISTORY_STORE_KEY] = {"version": 1, "minor_version": 1, "key": HISTORY_STORE_KEY, "data": [old]}
        client = await hass_ws_client(hass)

        (entry,) = (await _send(client, "config/get_change_history"))["result"]["entries"]
        assert entry == {
            **old,
            "changes": {
                "NUMERIC_PIN_CODE": {"old": None, "new": "***"},
                "MODE": {"old": "***", "new": "***"},
                "TIME": {"old": 1, "new": 2},
                "ACTIVE": {"old": False, "new": True},
            },
        }
        await hass.async_block_till_done()
        assert "1234" not in str(hass_storage[HISTORY_STORE_KEY])
        assert hass_storage[HISTORY_STORE_KEY]["minor_version"] == 2


class TestAcceptedDevice:
    """Accepting a device confirms it for the entry it was accepted on."""

    async def test_only_the_own_entry(
        self, hass: HomeAssistant, hass_ws_client: Any, entry: MockConfigEntry, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The same address can wait on two entries."""
        _add_entry(hass, entry_id="other")
        callbacks = {}
        for entry_id in (ENTRY_ID, "other"):
            issue_id = f"devices_delayed|{entry_id}-HmIP-RF|VCU0000009"
            callbacks[entry_id] = AsyncMock()
            monkeypatch.setitem(REPAIR_CALLBACKS, issue_id, callbacks[entry_id])
            ir.async_create_issue(
                hass,
                DOMAIN,
                issue_id,
                config_entry_id=entry_id,
                is_fixable=True,
                severity=ir.IssueSeverity.WARNING,
                translation_key="devices_delayed",
            )
        entry.runtime_data.central.json_rpc_client.accept_device_in_inbox = AsyncMock(return_value=True)

        response = await _send(await hass_ws_client(hass), "ccu/accept_inbox_device", device_address="VCU0000009")
        await hass.async_block_till_done()

        assert response["success"]
        callbacks[ENTRY_ID].assert_awaited_once()
        callbacks["other"].assert_not_awaited()


class TestCreateBackup:
    """The command stores the backup like the action does."""

    async def test_a_foreign_name_is_refused(
        self, hass: HomeAssistant, hass_ws_client: Any, entry: MockConfigEntry, tmp_path: Any
    ) -> None:
        """A plain name is taken, a path is not."""
        control = entry.runtime_data
        control.backup_directory = str(tmp_path / "backup")
        client = await hass_ws_client(hass)
        for name, success in (("../x.sbk", False), ("x.sbk", True)):
            control.central.create_backup_and_download = AsyncMock(return_value=Mock(filename=name, content=b"x"))
            assert (await _send(client, "ccu/create_backup"))["success"] is success
        assert [path.name for path in tmp_path.rglob("*.sbk")] == ["x.sbk"]
