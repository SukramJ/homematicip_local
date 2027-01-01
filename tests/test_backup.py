"""Test the backup platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

from collections.abc import Callable
import json
import os
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from openccu_loom_client.compat.aiohomematic.const import LoomSystemInformation
import pytest
from pytest_homeassistant.common import MockConfigEntry
import pytest_socket

from aiohomematic.const import CCUType, SystemInformation
from aiohomematic.exceptions import BaseHomematicException
from custom_components.homematicip_local.backup import (
    CcuLocalBackupAgent,
    async_get_backup_agents,
    async_notify_backup_listeners,
    async_register_backup_agents_listener,
)
from custom_components.homematicip_local.const import BACKEND_CCU, BACKEND_LOOM, DOMAIN
from custom_components.homematicip_local.control_unit import ControlUnit, signal_central_state_changed
from homeassistant.components.backup import AgentBackup, BackupAgentError, BackupNotFound
from homeassistant.components.backup.const import DATA_MANAGER
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.setup import async_setup_component


def _make_backup_data(*, filename: str = "backup_2026.tar.gz", content: bytes = b"backup-content") -> MagicMock:
    """Create mock backup data."""
    backup_data = MagicMock()
    backup_data.filename = filename
    backup_data.content = content
    return backup_data


def _make_control_unit(
    *, available: bool = True, name: str = "TestCCU", backup_directory: str = "backups"
) -> MagicMock:
    """Create mock control unit."""
    control_unit = MagicMock()
    control_unit.central.available = available
    control_unit.central.name = name
    control_unit.backup_directory = backup_directory
    control_unit.central.system_information = SystemInformation(ccu_type=CCUType.OPENCCU)
    control_unit.central.create_backup_and_download = AsyncMock()
    return control_unit


def _make_entry(*, control_unit: MagicMock, entry_id: str = "test-entry-id") -> MagicMock:
    """Create mock config entry with runtime_data."""
    entry = MagicMock()
    entry.runtime_data = control_unit
    entry.entry_id = entry_id
    return entry


def _make_agent_backup(
    *,
    backup_id: str = "test-backup-id",
    name: str = "Test Backup",
    date: str = "2026-02-10T12:00:00Z",
    size: int = 1024,
) -> AgentBackup:
    """Create a test AgentBackup."""
    return AgentBackup(
        addons=[],
        backup_id=backup_id,
        date=date,
        database_included=False,
        extra_metadata={},
        folders=[],
        homeassistant_included=True,
        homeassistant_version="2026.2.0",
        name=name,
        protected=False,
        size=size,
    )


class TestAsyncGetBackupAgents:
    """Tests for async_get_backup_agents."""

    @pytest.mark.parametrize(
        ("backend", "system_information", "offered"),
        [
            (BACKEND_LOOM, LoomSystemInformation(ccu_type=CCUType.OPENCCU_LITE, backup_available=True), True),
            (BACKEND_LOOM, LoomSystemInformation(ccu_type=CCUType.OPENCCU_LITE, backup_available=False), False),
            (BACKEND_LOOM, LoomSystemInformation(ccu_type=CCUType.OPENCCU, backup_available=False), False),
            (BACKEND_LOOM, LoomSystemInformation(ccu_type=CCUType.UNKNOWN), False),
            (BACKEND_CCU, SystemInformation(ccu_type=CCUType.OPENCCU), True),
            (BACKEND_CCU, SystemInformation(ccu_type=CCUType.CCU), False),
            (BACKEND_CCU, SystemInformation(ccu_type=CCUType.UNKNOWN), False),
        ],
        ids=[
            "loom-lite-backup",
            "loom-lite-no-backup",
            "loom-openccu-no-backup",
            "loom-unknown",
            "ccu-openccu",
            "ccu-original-ccu",
            "ccu-unknown",
        ],
    )
    async def test_agent_follows_has_backup(
        self,
        hass: HomeAssistant,
        tmp_path: Path,
        backend: str,
        system_information: SystemInformation,
        offered: bool,
    ) -> None:
        """An entry gets an agent if and only if its central's system_information.has_backup holds."""
        control_unit = _make_control_unit(backup_directory=str(tmp_path))
        control_unit.config.backend = backend
        control_unit.central.system_information = system_information
        entry = _make_entry(control_unit=control_unit)

        with patch.object(hass.config_entries, "async_loaded_entries", return_value=[entry]):
            agents = await async_get_backup_agents(hass)

        assert [agent.unique_id for agent in agents] == (["test-entry-id"] if offered else [])

    async def test_entry_without_backup_does_not_hide_others(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """An entry without backup is skipped while another entry still gets its agent."""
        without_backup = _make_control_unit(backup_directory=str(tmp_path))
        without_backup.central.system_information = SystemInformation(ccu_type=CCUType.CCU)
        with_backup = _make_control_unit(backup_directory=str(tmp_path))
        with_backup.central.system_information = SystemInformation(ccu_type=CCUType.OPENCCU)
        entries = [
            _make_entry(control_unit=without_backup, entry_id="ccu-entry"),
            _make_entry(control_unit=with_backup, entry_id="openccu-entry"),
        ]

        with patch.object(hass.config_entries, "async_loaded_entries", return_value=entries):
            agents = await async_get_backup_agents(hass)

        assert [agent.unique_id for agent in agents] == ["openccu-entry"]

    async def test_returns_agent_per_entry(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that one agent is returned per loaded config entry."""
        control_unit = _make_control_unit(backup_directory=str(tmp_path))
        entry = _make_entry(control_unit=control_unit)

        with patch.object(hass.config_entries, "async_loaded_entries", return_value=[entry]):
            agents = await async_get_backup_agents(hass)

        assert len(agents) == 1
        assert isinstance(agents[0], CcuLocalBackupAgent)

    async def test_returns_empty_for_no_entries(self, hass: HomeAssistant) -> None:
        """Test that empty list is returned when no entries exist."""
        with patch.object(hass.config_entries, "async_loaded_entries", return_value=[]):
            agents = await async_get_backup_agents(hass)

        assert agents == []


class TestBackupAgentListener:
    """Tests for backup agent listener registration."""

    async def test_notify_without_listeners(self, hass: HomeAssistant) -> None:
        """Test that notification without listeners does not fail."""
        async_notify_backup_listeners(hass)

    async def test_register_and_notify(self, hass: HomeAssistant) -> None:
        """Test listener registration and notification."""
        called: list[bool] = []
        listener: Callable[[], None] = lambda: called.append(True)

        remove = async_register_backup_agents_listener(hass, listener=listener)
        async_notify_backup_listeners(hass)

        assert len(called) == 1

        remove()
        async_notify_backup_listeners(hass)
        assert len(called) == 1  # Not called again after removal


class TestBackupAgentFollowsEntry:
    """The agent Home Assistant knows follows the entry through setup, reload and unload."""

    async def test_agent_appears_when_the_ccu_answers_after_the_start(
        self,
        hass: HomeAssistant,
        mock_config_entry_v2: MockConfigEntry,
        mock_control_unit: ControlUnit,
        tmp_path: Path,
    ) -> None:
        """What the CCU can do is unknown while it is off, so its first answer brings the agent."""
        pytest_socket.enable_socket()
        mock_control_unit.backup_directory = str(tmp_path)
        mock_control_unit.central.name = "TestCCU"
        mock_control_unit.central.system_information = SystemInformation()
        assert await async_setup_component(hass, "backup", {})
        await hass.async_block_till_done()
        agent_id = f"homematicip_local.{mock_config_entry_v2.entry_id}"
        with (
            patch("custom_components.homematicip_local.find_free_port", return_value=8765),
            patch(
                "custom_components.homematicip_local.control_unit.ControlConfig.create_control_unit",
                return_value=mock_control_unit,
            ),
        ):
            mock_config_entry_v2.add_to_hass(hass)
            await hass.config_entries.async_setup(mock_config_entry_v2.entry_id)
            await hass.async_block_till_done()
        assert agent_id not in hass.data[DATA_MANAGER].backup_agents

        mock_control_unit.central.system_information = SystemInformation(ccu_type=CCUType.OPENCCU)
        async_dispatcher_send(hass, signal_central_state_changed(entry_id=mock_config_entry_v2.entry_id))
        await hass.async_block_till_done()
        assert agent_id in hass.data[DATA_MANAGER].backup_agents

    async def test_agent_survives_reload(
        self,
        hass: HomeAssistant,
        mock_config_entry_v2: MockConfigEntry,
        mock_control_unit: ControlUnit,
        tmp_path: Path,
    ) -> None:
        """
        A reloaded entry keeps its backup agent, an unloaded entry loses it.

        Home Assistant rebuilds the agent list the moment it is notified, and
        only a loaded entry contributes an agent. Notified from inside
        async_setup_entry the entry is still in setup, so the agent the unload
        removed never came back until Home Assistant was restarted.
        """
        pytest_socket.enable_socket()
        mock_control_unit.backup_directory = str(tmp_path)
        mock_control_unit.central.name = "TestCCU"
        mock_control_unit.central.system_information = SystemInformation(ccu_type=CCUType.OPENCCU)
        assert await async_setup_component(hass, "backup", {})
        await hass.async_block_till_done()
        agent_id = f"homematicip_local.{mock_config_entry_v2.entry_id}"

        with (
            patch("custom_components.homematicip_local.find_free_port", return_value=8765),
            patch(
                "custom_components.homematicip_local.control_unit.ControlConfig.create_control_unit",
                return_value=mock_control_unit,
            ),
        ):
            mock_config_entry_v2.add_to_hass(hass)
            await hass.config_entries.async_setup(mock_config_entry_v2.entry_id)
            await hass.async_block_till_done()
            assert mock_config_entry_v2.state is ConfigEntryState.LOADED
            assert agent_id in hass.data[DATA_MANAGER].backup_agents

            await hass.config_entries.async_reload(mock_config_entry_v2.entry_id)
            await hass.async_block_till_done()
            assert mock_config_entry_v2.state is ConfigEntryState.LOADED
            assert agent_id in hass.data[DATA_MANAGER].backup_agents

            await hass.config_entries.async_unload(mock_config_entry_v2.entry_id)
            await hass.async_block_till_done()
            assert agent_id not in hass.data[DATA_MANAGER].backup_agents


class TestTwoEntriesShareADirectory:
    """Every entry stores into the same directory unless the user sets another one."""

    @staticmethod
    def _agent(*, hass: HomeAssistant, directory: Path, name: str) -> CcuLocalBackupAgent:
        central = MagicMock()
        central.available = True
        central.name = name
        central.create_backup_and_download = AsyncMock(return_value=_make_backup_data(filename=f"{name}.sbk"))
        return CcuLocalBackupAgent(
            hass=hass, central=central, backup_directory=str(directory), name=f"CCU {name}", unique_id=name
        )

    async def test_a_backup_of_a_removed_entry_stays_listed(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """An entry that was set up anew takes over what its predecessor stored."""
        await self._agent(hass=hass, directory=tmp_path, name="old").async_upload_backup(
            open_stream=AsyncMock(), backup=_make_agent_backup()
        )
        assert len(await self._agent(hass=hass, directory=tmp_path, name="new").async_list_backups()) == 1

    async def test_each_entry_keeps_and_deletes_its_own_backup(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """One Home Assistant backup stored at both locations leaves nothing behind once both deleted it."""
        for name in ("ccu-a", "ccu-b"):
            MockConfigEntry(domain=DOMAIN, entry_id=name).add_to_hass(hass)
            await self._agent(hass=hass, directory=tmp_path, name=name).async_upload_backup(
                open_stream=AsyncMock(), backup=_make_agent_backup()
            )
        # Home Assistant rebuilds the agents, so they read the records from the disk.
        first, second = (self._agent(hass=hass, directory=tmp_path, name=name) for name in ("ccu-a", "ccu-b"))
        await first.async_delete_backup("test-backup-id")
        assert await first.async_list_backups() == []
        assert len(await second.async_list_backups()) == 1
        assert not (tmp_path / "ccu-a.sbk").exists()
        assert (tmp_path / "ccu-b.sbk").exists()
        await second.async_delete_backup("test-backup-id")
        assert os.listdir(tmp_path) == []


class TestCcuLocalBackupAgent:
    """Tests for CcuLocalBackupAgent."""

    async def test_agent_id(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test agent_id format."""
        agent = self._make_agent(hass=hass, backup_dir=tmp_path)
        assert agent.agent_id == "homematicip_local.test-entry-id"

    async def test_delete_backup(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test deleting a backup removes metadata and CCU backup files."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

        meta_path = tmp_path / "test-backup-id_test-entry-id_meta.json"
        ccu_path = tmp_path / "backup_2026.tar.gz"
        assert meta_path.exists()
        assert ccu_path.exists()

        await agent.async_delete_backup("test-backup-id")

        assert not meta_path.exists()
        assert not ccu_path.exists()
        assert await agent.async_list_backups() == []

    async def test_delete_backup_not_found(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that BackupNotFound is raised when deleting missing backup."""
        agent = self._make_agent(hass=hass, backup_dir=tmp_path)

        with pytest.raises(BackupNotFound):
            await agent.async_delete_backup("nonexistent")

    async def test_delete_backup_os_error(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that OSError during delete is wrapped in BackupAgentError."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

        # Ensure backups are loaded so _load_backups is not called during delete
        await agent.async_list_backups()

        with (
            patch.object(hass, "async_add_executor_job", side_effect=OSError("permission denied")),
            pytest.raises(BackupAgentError, match="Failed to delete backup"),
        ):
            await agent.async_delete_backup("test-backup-id")

    async def test_delete_backup_with_fresh_agent(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test deleting a backup with a fresh agent instance (simulates HA restart)."""
        backup = _make_agent_backup()

        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        # Agent 1: handles the upload
        agent1 = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        await agent1.async_upload_backup(open_stream=AsyncMock(), backup=backup)

        meta_path = tmp_path / "test-backup-id_test-entry-id_meta.json"
        ccu_path = tmp_path / "backup_2026.tar.gz"
        assert meta_path.exists()
        assert ccu_path.exists()

        # Agent 2: fresh instance (as if HA restarted), handles the delete
        agent2 = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        await agent2.async_delete_backup("test-backup-id")

        assert not meta_path.exists()
        assert not ccu_path.exists()

    async def test_download_backup_not_supported(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that download raises BackupAgentError (agent only stores CCU backups)."""
        agent = self._make_agent(hass=hass, backup_dir=tmp_path)

        with pytest.raises(BackupAgentError, match="Download not supported"):
            await agent.async_download_backup("test-backup-id")

    async def test_get_backup(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test retrieving a backup by ID."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

        result = await agent.async_get_backup("test-backup-id")
        assert result.backup_id == "test-backup-id"

    async def test_get_backup_ccu_deleted(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that BackupNotFound is raised when CCU backup file was deleted."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

        # Delete the CCU file externally
        (tmp_path / "backup_2026.tar.gz").unlink()

        with pytest.raises(BackupNotFound):
            await agent.async_get_backup("test-backup-id")

    async def test_get_backup_not_found(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that BackupNotFound is raised for missing backup."""
        agent = self._make_agent(hass=hass, backup_dir=tmp_path)

        with pytest.raises(BackupNotFound):
            await agent.async_get_backup("nonexistent")

    async def test_list_backups_empty(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test listing backups from empty directory."""
        agent = self._make_agent(hass=hass, backup_dir=tmp_path)
        backups = await agent.async_list_backups()
        assert backups == []

    async def test_load_from_disk(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that backups are loaded from existing metadata files on disk."""
        backup = _make_agent_backup()
        ccu_filename = "ccu_backup.sbk"
        meta_name = "test-backup-id_meta.json"

        # Create files on disk before agent starts
        (tmp_path / ccu_filename).write_bytes(b"fake-ccu-backup")
        (tmp_path / meta_name).write_text(
            json.dumps({"backup": backup.as_dict(), "ccu_backup_filename": ccu_filename}),
            encoding="utf-8",
        )

        agent = self._make_agent(hass=hass, backup_dir=tmp_path)
        backups = await agent.async_list_backups()

        assert len(backups) == 1
        assert backups[0].backup_id == "test-backup-id"

    async def test_load_skips_a_record_of_another_shape(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """A record this version cannot read does not hide the others."""
        backup = _make_agent_backup()
        (tmp_path / "ccu_backup.sbk").write_bytes(b"fake-ccu-backup")
        for name, folders in (("a", ["unknown"]), ("b", [])):
            (tmp_path / f"{name}_meta.json").write_text(
                json.dumps(
                    {"backup": {**backup.as_dict(), "folders": folders}, "ccu_backup_filename": "ccu_backup.sbk"}
                ),
                encoding="utf-8",
            )
        (tmp_path / "c_meta.json").write_text("[]", encoding="utf-8")
        assert len(await self._make_agent(hass=hass, backup_dir=tmp_path).async_list_backups()) == 1

    async def test_load_skips_corrupt_metadata(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that corrupt metadata files are skipped gracefully."""
        meta_name = "corrupt_backup_meta.json"

        (tmp_path / meta_name).write_text("not valid json", encoding="utf-8")

        agent = self._make_agent(hass=hass, backup_dir=tmp_path)
        backups = await agent.async_list_backups()

        assert backups == []

    async def test_load_skips_legacy_metadata_without_ccu(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that legacy metadata without CCU backup reference is cleaned up."""
        backup = _make_agent_backup()
        meta_name = "test-backup-id_meta.json"

        # Legacy format: plain AgentBackup dict without ccu_backup_filename
        (tmp_path / meta_name).write_text(
            json.dumps(backup.as_dict()),
            encoding="utf-8",
        )

        agent = self._make_agent(hass=hass, backup_dir=tmp_path)
        backups = await agent.async_list_backups()

        assert backups == []
        assert not (tmp_path / meta_name).exists()  # Cleaned up

    async def test_load_skips_orphaned_metadata(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that metadata without CCU backup file is cleaned up."""
        backup = _make_agent_backup()
        meta_name = "test-backup-id_meta.json"

        # Only create metadata, no CCU backup file
        (tmp_path / meta_name).write_text(
            json.dumps({"backup": backup.as_dict(), "ccu_backup_filename": "missing.sbk"}),
            encoding="utf-8",
        )

        agent = self._make_agent(hass=hass, backup_dir=tmp_path)
        backups = await agent.async_list_backups()

        assert backups == []
        assert not (tmp_path / meta_name).exists()  # Cleaned up

    async def test_nonexistent_directory(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that nonexistent backup directory returns empty list."""
        agent = self._make_agent(hass=hass, backup_dir=tmp_path / "nonexistent")
        backups = await agent.async_list_backups()
        assert backups == []

    async def test_upload_and_list(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that uploading creates metadata and CCU backup, and backup appears in list."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        await agent.async_upload_backup(
            open_stream=AsyncMock(),
            backup=backup,
        )

        # Verify metadata file was written with correct name
        meta_path = tmp_path / "test-backup-id_test-entry-id_meta.json"
        assert meta_path.exists()

        # Verify metadata content
        meta_data = json.loads(meta_path.read_text(encoding="utf-8"))
        assert meta_data["backup"]["backup_id"] == "test-backup-id"
        assert meta_data["ccu_backup_filename"] == "backup_2026.tar.gz"

        # Verify CCU backup was created
        ccu_path = tmp_path / "backup_2026.tar.gz"
        assert ccu_path.exists()
        assert ccu_path.read_bytes() == b"backup-content"

        # Verify backup appears in list
        backups = await agent.async_list_backups()
        assert len(backups) == 1
        assert backups[0].backup_id == "test-backup-id"

    async def test_upload_backup_os_error(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that OSError during upload metadata write is wrapped in BackupAgentError."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        with (
            patch("atomicwrites.AtomicWriter.commit", side_effect=OSError("disk full")),
            pytest.raises(BackupAgentError, match="Failed to save backup metadata"),
        ):
            await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

    async def test_upload_backup_os_error_cleans_up_ccu_backup(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that CCU backup file is removed when metadata write fails."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        ccu_path = tmp_path / "backup_2026.tar.gz"

        # The CCU backup is written, the record is not.
        with (
            patch("atomicwrites.AtomicWriter.commit", side_effect=OSError("disk full")),
            pytest.raises(BackupAgentError, match="Failed to save backup metadata"),
        ):
            await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

        # Neither the CCU backup nor a part of the record stays
        assert not ccu_path.exists()
        assert os.listdir(tmp_path) == []

    async def test_upload_ccu_backup_fails(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that CCU backup failure raises BackupAgentError."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        central.create_backup_and_download = AsyncMock(side_effect=BaseHomematicException("connection lost"))

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        with pytest.raises(BackupAgentError, match="Failed to create CCU backup"):
            await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

    async def test_upload_ccu_backup_returns_none(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that None backup data raises BackupAgentError."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        central.create_backup_and_download = AsyncMock(return_value=None)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        with pytest.raises(BackupAgentError, match="no data returned"):
            await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

    async def test_upload_ccu_unavailable(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that unavailable CCU raises BackupAgentError."""
        central = MagicMock()
        central.available = False
        central.name = "TestCCU"
        central.create_backup_and_download = AsyncMock()

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        with pytest.raises(BackupAgentError, match="is not available"):
            await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

        central.create_backup_and_download.assert_not_awaited()

    async def test_upload_creates_ccu_backup(self, hass: HomeAssistant, tmp_path: Path) -> None:
        """Test that uploading a backup creates a CCU backup."""
        central = MagicMock()
        central.available = True
        central.name = "TestCCU"
        backup_data = _make_backup_data()
        central.create_backup_and_download = AsyncMock(return_value=backup_data)

        agent = self._make_agent(hass=hass, backup_dir=tmp_path, central=central)
        backup = _make_agent_backup()

        await agent.async_upload_backup(open_stream=AsyncMock(), backup=backup)

        central.create_backup_and_download.assert_awaited_once()
        assert (tmp_path / "backup_2026.tar.gz").exists()
        assert (tmp_path / "backup_2026.tar.gz").read_bytes() == b"backup-content"

    def _make_agent(
        self,
        *,
        hass: HomeAssistant,
        backup_dir: Path,
        central: MagicMock | None = None,
    ) -> CcuLocalBackupAgent:
        """Create a test backup agent."""
        if central is None:
            central = MagicMock()
            central.available = True
            central.name = "TestCCU"
            central.create_backup_and_download = AsyncMock(return_value=None)
        return CcuLocalBackupAgent(
            hass=hass,
            central=central,
            backup_directory=str(backup_dir),
            name="CCU Test",
            unique_id="test-entry-id",
        )
