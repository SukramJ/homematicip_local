"""Entities reserved for administrators, backup files, and commands of one config entry."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
import stat
from typing import Any
from unittest.mock import AsyncMock, Mock

from openccu_loom_client.compat.aiohomematic.model import custom as loom_custom, hub as loom_hub
from openccu_loom_client.compat.aiohomematic.model.hub import singletons as loom_singletons
import pytest
from pytest_homeassistant.common import MockConfigEntry, MockUser

from aiohomematic.const import IDENTIFIER_SEPARATOR, BackupData
from aiohomematic.model.custom import CustomDpIpAccessPermission, CustomDpSwitch
from aiohomematic.model.generic import DpSwitch
from aiohomematic.model.hub import InstallModeDpButton, ProgramDpButton
from custom_components.homematicip_local import device_action
from custom_components.homematicip_local.backup import CcuLocalBackupAgent
from custom_components.homematicip_local.button import AioHomematicProgramButton, HmipLocalCreateBackupButton
from custom_components.homematicip_local.const import DOMAIN
from custom_components.homematicip_local.loom_editor import ws_loom_editor_subscribe
from custom_components.homematicip_local.notify import HmipTextDisplayNotifyEntity
from custom_components.homematicip_local.repairs import REPAIR_CALLBACKS
import custom_components.homematicip_local.services as hm_services
from custom_components.homematicip_local.switch import AioHomematicSwitch
from custom_components.homematicip_local.update import AioHomematicHubUpdate
from homeassistant.components.backup import BackupAgentError
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError, Unauthorized
from homeassistant.helpers import device_registry as dr, issue_registry as ir

from tests.test_backup import _make_agent_backup

# pylint: disable=protected-access


@pytest.fixture
async def user(hass: HomeAssistant) -> MockUser:
    """Return a member of the default group "Users"."""
    group = await hass.auth.async_get_group("system-users")
    return MockUser(groups=[group]).add_to_hass(hass)


def _entity(cls: type[Any], hass: HomeAssistant, *, data_point: Any = None, control_unit: Any = None) -> Any:
    """Create an entity without the registration its constructor does."""
    entity = object.__new__(cls)
    entity.hass = hass
    entity._data_point = data_point
    entity._cu = control_unit
    return entity


def _control_unit(directory: Path, *, filename: str = "ccu-3.79.6-2026-12-31-2140.sbk") -> Mock:
    """Return a control unit whose system delivers a backup."""
    control_unit = Mock(backup_directory=str(directory))
    control_unit.central.create_backup_and_download = AsyncMock(
        return_value=BackupData(filename=filename, content=b"archive")
    )
    return control_unit


class TestReservedButtons:
    """Backup and pairing are for administrators and automations."""

    async def test_backup(self, hass: HomeAssistant, tmp_path: Path, user: MockUser, hass_admin_user: MockUser) -> None:
        """The button follows the rule of the action that does the same."""
        control_unit = _control_unit(tmp_path / "backup")
        button = _entity(HmipLocalCreateBackupButton, hass, control_unit=control_unit)

        button.async_set_context(Context(user_id=user.id))
        with pytest.raises(Unauthorized):
            await button.async_press()
        control_unit.central.create_backup_and_download.assert_not_awaited()

        for context in (Context(user_id=hass_admin_user.id), Context()):
            button.async_set_context(context)
            await button.async_press()
        assert control_unit.central.create_backup_and_download.await_count == 2

    @pytest.mark.parametrize("dp_class", [InstallModeDpButton, loom_singletons.InstallModeDpButton])
    async def test_pairing(
        self, hass: HomeAssistant, user: MockUser, hass_admin_user: MockUser, dp_class: type[Any]
    ) -> None:
        """Both backends put the pairing button among the program buttons."""
        data_point = Mock(spec=dp_class)
        button = _entity(AioHomematicProgramButton, hass, data_point=data_point)

        button.async_set_context(Context(user_id=user.id))
        with pytest.raises(Unauthorized):
            await button.async_press()
        data_point.press.assert_not_awaited()

        for context in (Context(user_id=hass_admin_user.id), Context()):
            button.async_set_context(context)
            await button.async_press()
        assert data_point.press.await_count == 2

    @pytest.mark.parametrize("dp_class", [ProgramDpButton, loom_hub.ProgramDpButton])
    async def test_programs_stay_open(self, hass: HomeAssistant, user: MockUser, dp_class: type[Any]) -> None:
        """Every user may run a program."""
        data_point = Mock(spec=dp_class)
        button = _entity(AioHomematicProgramButton, hass, data_point=data_point)
        button.async_set_context(Context(user_id=user.id))
        await button.async_press()
        data_point.press.assert_awaited_once()


def _switch(dp_class: type[Any], *, channel_type: str | None, parameter: str | None = None) -> Mock:
    """Return a switch data point of a channel."""
    data_point = Mock(spec=dp_class, channel=Mock(type_name=channel_type) if channel_type else None)
    if parameter:
        data_point.parameter = parameter
    data_point.turn_on = AsyncMock()
    data_point.turn_off = AsyncMock()
    return data_point


class TestAccessRightSwitches:
    """A switch that lets somebody into the home is for administrators and automations."""

    @pytest.mark.parametrize(
        ("dp_class", "channel_type", "parameter"),
        [
            (CustomDpIpAccessPermission, "ACCESS_RECEIVER", None),
            (loom_custom.CustomDpSwitch, "ACCESS_TRANSCEIVER", None),
            (DpSwitch, "ACCESS_RECEIVER", "PERMISSION_STATE"),
            (DpSwitch, "ACCESS_TRANSCEIVER", "ACCESS_AUTHORIZATION"),
        ],
    )
    async def test_access_rights(
        self,
        hass: HomeAssistant,
        user: MockUser,
        hass_admin_user: MockUser,
        dp_class: type[Any],
        channel_type: str,
        parameter: str | None,
    ) -> None:
        """Granting and revoking follow the same rule."""
        data_point = _switch(dp_class, channel_type=channel_type, parameter=parameter)
        switch = _entity(AioHomematicSwitch, hass, data_point=data_point)

        switch.async_set_context(Context(user_id=user.id))
        for method in (switch.async_turn_on, switch.async_turn_off):
            with pytest.raises(Unauthorized):
                await method()
        data_point.turn_on.assert_not_awaited()
        data_point.turn_off.assert_not_awaited()

        for context in (Context(user_id=hass_admin_user.id), Context()):
            switch.async_set_context(context)
            await switch.async_turn_on()
            await switch.async_turn_off()
        assert (data_point.turn_on.await_count, data_point.turn_off.await_count) == (2, 2)

    @pytest.mark.parametrize(
        ("dp_class", "channel_type", "parameter"),
        [
            (CustomDpSwitch, "SWITCH_VIRTUAL_RECEIVER", None),
            (loom_custom.CustomDpSwitch, None, None),
            (DpSwitch, "ACCESS_RECEIVER", "AUTO_RELOCK_STATE"),
        ],
    )
    async def test_other_switches_stay_open(
        self, hass: HomeAssistant, user: MockUser, dp_class: type[Any], channel_type: str | None, parameter: str | None
    ) -> None:
        """Every user may switch them."""
        data_point = _switch(dp_class, channel_type=channel_type, parameter=parameter)
        switch = _entity(AioHomematicSwitch, hass, data_point=data_point)
        switch.async_set_context(Context(user_id=user.id))
        await switch.async_turn_on()
        data_point.turn_on.assert_awaited_once()


INVALID_NAMES = ["../../x.sbk", "/etc/x.sbk", "a\\b.sbk", "", ".", "..", ".hidden.sbk", "x\0.sbk", "id_meta.json"]


def _agent(hass: HomeAssistant, control_unit: Mock) -> CcuLocalBackupAgent:
    """Return the backup agent of a control unit."""
    return CcuLocalBackupAgent(
        hass=hass,
        central=control_unit.central,
        backup_directory=control_unit.backup_directory,
        name="CCU",
        unique_id="ccu",
    )


def _files(directory: Path) -> list[str]:
    """Return the names of all files below a directory."""
    return [path.name for path in directory.rglob("*") if path.is_file()]


async def _backup_by_agent(hass: HomeAssistant, control_unit: Mock) -> None:
    await _agent(hass, control_unit).async_upload_backup(open_stream=Mock(), backup=_make_agent_backup())


async def _backup_by_button(hass: HomeAssistant, control_unit: Mock) -> None:
    await _entity(HmipLocalCreateBackupButton, hass, control_unit=control_unit).async_press()


async def _backup_by_service(hass: HomeAssistant, control_unit: Mock) -> None:
    entry = MockConfigEntry(domain=DOMAIN, entry_id="ccu", state=ConfigEntryState.LOADED)
    entry.runtime_data = control_unit
    entry.add_to_hass(hass)
    await hm_services._async_service_create_ccu_backup(hass=hass, service=Mock(data={"entry_id": "ccu"}))


async def _backup_by_update(hass: HomeAssistant, control_unit: Mock) -> None:
    await _entity(AioHomematicHubUpdate, hass, control_unit=control_unit)._async_create_backup()


BACKUP_WRITERS = [_backup_by_agent, _backup_by_button, _backup_by_service, _backup_by_update]


class TestBackupFiles:
    """A backup stays inside its directory, has a file of its own and is readable for its owner."""

    async def test_a_name_with_a_version_keeps_it(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """The number goes in front of the ending; an encrypted archive has two."""
        for filename, second in (
            ("ccu-3.79.6-2026.sbk", "ccu-3.79.6-2026_2.sbk"),
            ("box-1.0.sbk.age", "box-1.0_2.sbk.age"),
            ("plain", "plain_2"),
        ):
            for _ in range(2):
                await _backup_by_button(hass, _control_unit(tmp_path, filename=filename))
            assert (tmp_path / filename).exists()
            assert (tmp_path / second).exists()

    async def test_an_unfinished_file_is_removed(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """A write that fails leaves no archive that cannot be restored."""
        control_unit = _control_unit(tmp_path)
        control_unit.central.create_backup_and_download.return_value = Mock(filename="x.sbk", content="no bytes")
        with pytest.raises(TypeError):
            await _backup_by_button(hass, control_unit)
        assert _files(tmp_path) == []

    async def test_metadata_with_a_foreign_name_deletes_nothing(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """The name was stored with the metadata and is checked again when it is read."""
        directory = tmp_path / "backup"
        directory.mkdir()
        outside = tmp_path / "configuration.yaml"
        outside.write_text("keep")
        meta = directory / "test-backup-id_meta.json"
        meta.write_text(
            json.dumps({"backup": _make_agent_backup().as_dict(), "ccu_backup_filename": "../configuration.yaml"})
        )
        agent = _agent(hass, _control_unit(directory))

        assert await agent.async_list_backups() == []
        with pytest.raises(BackupAgentError):
            await agent.async_delete_backup("test-backup-id")
        assert outside.exists()
        assert meta.exists()

    @pytest.mark.parametrize("writer", BACKUP_WRITERS)
    async def test_modes_and_unique_names(self, hass: HomeAssistant, tmp_path: Path, writer: Any) -> None:
        """Two backups of one minute are two files."""
        directory = tmp_path / "backup"
        control_unit = _control_unit(directory)
        await writer(hass, control_unit)
        await _backup_by_button(hass, control_unit)

        files = sorted(directory.glob("*.sbk"))
        assert {file.name for file in files} == {"ccu-3.79.6-2026-12-31-2140.sbk", "ccu-3.79.6-2026-12-31-2140_2.sbk"}
        assert {stat.S_IMODE(file.stat().st_mode) for file in files} == {0o600}
        assert stat.S_IMODE(directory.stat().st_mode) == 0o700

    @pytest.mark.parametrize("filename", INVALID_NAMES)
    @pytest.mark.parametrize("writer", BACKUP_WRITERS)
    async def test_only_a_plain_name_is_taken(
        self, hass: HomeAssistant, tmp_path: Path, writer: Any, filename: str
    ) -> None:
        """The backend names the file, the integration chooses the place."""
        # An absolute name of the test stays inside its own directory.
        filename = filename.replace("/etc", str(tmp_path / "etc"))
        (tmp_path / "etc").mkdir()
        with pytest.raises(HomeAssistantError):
            await writer(hass, _control_unit(tmp_path / "a" / "b" / "backup", filename=filename))
        assert _files(tmp_path) == []

    async def test_the_agent_remembers_the_name_it_used(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Deleting one backup leaves the file of another."""
        control_unit = _control_unit(tmp_path)
        await _backup_by_button(hass, control_unit)
        agent = _agent(hass, control_unit)
        await agent.async_upload_backup(open_stream=Mock(), backup=_make_agent_backup())
        await agent.async_delete_backup("test-backup-id")
        assert _files(tmp_path) == ["ccu-3.79.6-2026-12-31-2140.sbk"]


class TestDelayedDevices:
    """Confirming the new devices of one entry leaves those of another alone."""

    async def test_only_the_own_entry(self, hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch) -> None:
        """The callbacks of all entries share one dictionary."""
        callbacks: dict[str, AsyncMock] = {}
        for entry_id in ("ccu_a", "ccu_b"):
            entry = MockConfigEntry(domain=DOMAIN, entry_id=entry_id, state=ConfigEntryState.LOADED)
            entry.runtime_data = Mock()
            entry.add_to_hass(hass)
            issue_id = f"devices_delayed|{entry_id}-HmIP-RF|ABC0001"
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

        await hm_services._async_service_confirm_all_delayed_devices(
            hass=hass, service=Mock(data={"entry_id": "ccu_a"})
        )

        callbacks["ccu_a"].assert_awaited_once_with(device_name="")
        callbacks["ccu_b"].assert_not_awaited()
        registry = ir.async_get(hass)
        assert registry.async_get_issue(DOMAIN, "devices_delayed|ccu_a-HmIP-RF|ABC0001") is None
        assert registry.async_get_issue(DOMAIN, "devices_delayed|ccu_b-HmIP-RF|ABC0001") is not None


class TestDeviceActions:
    """A device action of an entry that is not loaded."""

    async def test_no_actions_and_a_clear_error(self, hass: HomeAssistant) -> None:
        """The editor offers nothing, and a running automation is told why."""
        entry = MockConfigEntry(domain=DOMAIN, title="My CCU", state=ConfigEntryState.SETUP_RETRY)
        entry.add_to_hass(hass)
        device = dr.async_get(hass).async_get_or_create(
            config_entry_id=entry.entry_id, identifiers={(DOMAIN, f"ABC0001{IDENTIFIER_SEPARATOR}x-HmIP-RF")}
        )
        assert await device_action.async_get_actions(hass, device.id) == []
        with pytest.raises(HomeAssistantError) as exc_info:
            await device_action.async_call_action_from_config(
                hass, {"device_id": device.id, "type": "press_short", "subtype": 1}, {}, None
            )
        assert exc_info.value.translation_key == "entry_not_loaded"
        assert exc_info.value.translation_placeholders == {"name": "My CCU"}


class TestDisplayText:
    """The notify entity stores what it shows, so the text has a length."""

    @pytest.mark.parametrize("text", [{"message": "x" * 1001}, {"message": "x", "title": "x" * 1001}])
    async def test_a_long_text_is_refused(self, hass: HomeAssistant, text: dict[str, str]) -> None:
        """Nothing is sent, not even the title."""
        display = _entity(HmipTextDisplayNotifyEntity, hass, data_point=Mock(send_text=AsyncMock()))
        display._current_state = {}
        display._store = None
        with pytest.raises(ServiceValidationError):
            await display.async_send_message(**text)
        display._data_point.send_text.assert_not_awaited()


class TestEditorSubscription:
    """The stream of the device editor ends with the connection that asked for it."""

    @pytest.mark.parametrize("fails", [False, True])
    async def test_a_connection_that_closes_while_the_stream_opens(
        self, hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch, fails: bool
    ) -> None:
        """The listener is removed as soon as it exists, and nobody is answered."""
        remove = Mock()
        opening = asyncio.Event()

        async def add_listener(*, on_frame: Any) -> Any:
            await opening.wait()
            if fails:
                raise RuntimeError
            return remove

        relay = Mock(add_listener=add_listener)
        monkeypatch.setattr("custom_components.homematicip_local.loom_editor._get_relay", Mock(return_value=relay))
        connection = Mock(subscriptions={}, user=Mock(is_admin=True))

        ws_loom_editor_subscribe(hass, connection, {"id": 7, "type": "x", "entry_id": "loom"})
        await asyncio.sleep(0)
        # What Home Assistant does when the browser goes away.
        for key, unsubscribe in list(connection.subscriptions.items()):
            unsubscribe()
            del connection.subscriptions[key]
        opening.set()
        await hass.async_block_till_done()

        assert remove.call_count == (0 if fails else 1)
        assert connection.subscriptions == {}
        connection.send_result.assert_not_called()
