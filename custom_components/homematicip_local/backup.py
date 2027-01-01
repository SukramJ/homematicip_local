"""Backup platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Coroutine
from functools import partial
import json
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, NamedTuple

from aiohomematic.central import CentralUnit
from aiohomematic.exceptions import BaseHomematicException
from homeassistant.components.backup import AgentBackup, BackupAgent, BackupAgentError, BackupNotFound
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.util.file import WriteError, write_utf8_file_atomic

from .backup_files import METADATA_SUFFIX, async_save_backup, is_valid_backup_filename
from .const import DOMAIN
from .control_unit import signal_central_state_changed
from .support import LOOM_ADMIN_ROLE_HINT, loom_forbidden_error

if TYPE_CHECKING:
    from . import HomematicConfigEntry

_LOGGER = logging.getLogger(__name__)
_DATA_BACKUP_AGENT_LISTENERS: Final = f"{DOMAIN}_backup_agent_listeners"


async def async_get_backup_agents(
    hass: HomeAssistant,
    **kwargs: Any,
) -> list[BackupAgent]:
    """Return a list of backup agents."""
    agents: list[BackupAgent] = []
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        control_unit = entry.runtime_data
        # Only a system that can create a backup gets an agent. For aiohomematic's
        # own SystemInformation that is ccu_type == OPENCCU; an openccu-loom central
        # reports it from the daemon's per-central feature map.
        if not control_unit.central.system_information.has_backup:
            continue
        agents.append(
            CcuLocalBackupAgent(
                hass=hass,
                central=control_unit.central,
                backup_directory=control_unit.backup_directory,
                name=f"CCU {control_unit.central.name}",
                unique_id=entry.entry_id,
            )
        )
    return agents


@callback
def async_register_backup_agents_listener(
    hass: HomeAssistant,
    *,
    listener: Callable[[], None],
    **kwargs: Any,
) -> Callable[[], None]:
    """Register a listener to be called when agents are added or removed."""
    hass.data.setdefault(_DATA_BACKUP_AGENT_LISTENERS, []).append(listener)

    @callback
    def remove_listener() -> None:
        """Remove the listener."""
        hass.data[_DATA_BACKUP_AGENT_LISTENERS].remove(listener)
        if not hass.data[_DATA_BACKUP_AGENT_LISTENERS]:
            del hass.data[_DATA_BACKUP_AGENT_LISTENERS]

    return remove_listener


@callback
def async_notify_backup_listeners(hass: HomeAssistant) -> None:
    """Notify backup agent listeners of config entry changes."""
    for listen in hass.data.get(_DATA_BACKUP_AGENT_LISTENERS, []):
        listen()


@callback
def async_follow_backup_support(*, hass: HomeAssistant, entry: HomematicConfigEntry) -> None:
    """
    Notify the backup agent listeners when the entry starts or stops offering backups.

    Home Assistant rebuilds its agents the moment it is notified, and
    async_get_backup_agents only sees a loaded entry, so the notification follows
    the entry's state. It follows the central's state as well: a CCU that is off
    when Home Assistant starts tells only later that it can create a backup.
    """
    control_unit = entry.runtime_data
    offered = control_unit.central.system_information.has_backup

    @callback
    def check() -> None:
        """Notify once the central's answer changed."""
        nonlocal offered
        if (has_backup := control_unit.central.system_information.has_backup) != offered:
            offered = has_backup
            async_notify_backup_listeners(hass)

    entry.async_on_unload(entry.async_on_state_change(partial(async_notify_backup_listeners, hass)))
    entry.async_on_unload(async_dispatcher_connect(hass, signal_central_state_changed(entry_id=entry.entry_id), check))


class _StoredBackup(NamedTuple):
    """A CCU backup and the record that links it to a Home Assistant backup."""

    backup: AgentBackup
    ccu_filename: str
    meta_path: Path


class CcuLocalBackupAgent(BackupAgent):
    """Backup agent storing CCU backups alongside HA backup metadata."""

    domain = DOMAIN

    def __init__(
        self,
        *,
        hass: HomeAssistant,
        central: CentralUnit,
        backup_directory: str,
        name: str,
        unique_id: str,
    ) -> None:
        """Initialize the backup agent."""
        super().__init__()
        self._hass = hass
        self._central = central
        self._backup_dir = Path(backup_directory)
        self.name = name
        self.unique_id = unique_id
        self._backups: dict[str, _StoredBackup] = {}
        self._loaded_backups = False

    async def async_delete_backup(self, backup_id: str, **kwargs: Any) -> None:
        """Delete a backup's metadata and associated CCU backup file."""
        if not self._loaded_backups:
            await self._load_backups()
        if backup_id not in self._backups:
            raise BackupNotFound(f"Backup {backup_id} not found")
        stored = self._backups[backup_id]
        try:
            # The record goes last: without it nobody would find a file that could not be deleted.
            await self._hass.async_add_executor_job((self._backup_dir / stored.ccu_filename).unlink, True)
            await self._hass.async_add_executor_job(stored.meta_path.unlink, True)
        except OSError as err:
            raise BackupAgentError(f"Failed to delete backup {backup_id}: {err}") from err
        _LOGGER.debug("Deleted backup %s", backup_id)
        self._backups.pop(backup_id)

    async def async_download_backup(
        self,
        backup_id: str,
        **kwargs: Any,
    ) -> AsyncIterator[bytes]:
        """
        Download a backup file.

        Not supported - this agent only stores CCU backups, not HA backup data.
        HA restore uses the local or cloud backup agent.
        """
        raise BackupAgentError("Download not supported: this agent only stores CCU backups")

    async def async_get_backup(
        self,
        backup_id: str,
        **kwargs: Any,
    ) -> AgentBackup:
        """Return a backup."""
        if not self._loaded_backups:
            await self._load_backups()
        if backup_id not in self._backups:
            raise BackupNotFound(f"Backup {backup_id} not found")
        stored = self._backups[backup_id]
        if not await self._hass.async_add_executor_job((self._backup_dir / stored.ccu_filename).exists):
            _LOGGER.debug("Removing tracked backup (%s) - CCU file %s does not exist", backup_id, stored.ccu_filename)
            self._backups.pop(backup_id)
            raise BackupNotFound(f"Backup {backup_id} not found")
        return stored.backup

    async def async_list_backups(self, **kwargs: Any) -> list[AgentBackup]:
        """List backups."""
        if not self._loaded_backups:
            await self._load_backups()
        return [stored.backup for stored in self._backups.values()]

    async def async_upload_backup(
        self,
        *,
        open_stream: Callable[[], Coroutine[Any, Any, AsyncIterator[bytes]]],
        backup: AgentBackup,
        **kwargs: Any,
    ) -> None:
        """
        Upload a backup.

        Create a CCU backup and persist metadata linking it to the HA backup.
        The HA backup tar is managed by HA core and not stored by this agent.
        """
        ccu_filename = await self._async_create_ccu_backup()

        # Several entries store into the same directory, and Home Assistant gives all of them the same backup.
        meta_path = self._backup_dir / f"{backup.backup_id}_{self.unique_id}{METADATA_SUFFIX}"
        meta_data = {
            "backup": backup.as_dict(),
            "ccu_backup_filename": ccu_filename,
            "entry_id": self.unique_id,
        }
        try:
            await self._hass.async_add_executor_job(
                write_utf8_file_atomic, str(meta_path), json.dumps(meta_data, ensure_ascii=False), True
            )
        except WriteError as err:
            await self._hass.async_add_executor_job((self._backup_dir / ccu_filename).unlink, True)
            raise BackupAgentError(f"Failed to save backup metadata: {err}") from err
        self._backups[backup.backup_id] = _StoredBackup(backup=backup, ccu_filename=ccu_filename, meta_path=meta_path)

    async def _async_create_ccu_backup(self) -> str:
        """Create a CCU backup and save it to the backup directory."""
        if not self._central.available:
            raise BackupAgentError(f"CCU {self._central.name} is not available, cannot create CCU backup")
        try:
            backup_data = await self._central.create_backup_and_download()
            if backup_data is None:
                raise BackupAgentError(f"Failed to create backup from CCU {self._central.name}: no data returned")
            try:
                backup_path = await async_save_backup(
                    hass=self._hass, directory=self._backup_dir, backup_data=backup_data
                )
            except (HomeAssistantError, OSError) as err:
                raise BackupAgentError(f"Failed to save backup of CCU {self._central.name}: {err}") from err
            _LOGGER.info(
                "CCU backup saved to %s (%d bytes)",
                backup_path,
                len(backup_data.content),
            )
        except loom_forbidden_error() as err:
            raise BackupAgentError(f"CCU backup for {self._central.name}: {LOOM_ADMIN_ROLE_HINT}") from err
        except BaseHomematicException as err:
            raise BackupAgentError(f"Failed to create CCU backup for {self._central.name}: {err}") from err
        return backup_path.name

    async def _load_backups(self) -> None:
        """Load backup metadata from disk."""
        other_entry_ids = {
            entry.entry_id
            for entry in self._hass.config_entries.async_entries(DOMAIN)
            if entry.entry_id != self.unique_id
        }
        backups = await self._hass.async_add_executor_job(self._read_backups, other_entry_ids)
        _LOGGER.debug("Loaded %s CCU backups for %s", len(backups), self.name)
        self._backups = backups
        self._loaded_backups = True

    def _read_backups(self, other_entry_ids: set[str]) -> dict[str, _StoredBackup]:
        """
        Read backup metadata files from disk.

        The records of another entry are left to its agent. A record that names
        no entry, or one that no longer exists, is everybody's.
        """
        backups: dict[str, _StoredBackup] = {}
        if not self._backup_dir.exists():
            return backups
        for meta_path in self._backup_dir.glob(f"*{METADATA_SUFFIX}"):
            try:
                meta_data = json.loads(meta_path.read_text(encoding="utf-8"))
                if meta_data.get("entry_id") in other_entry_ids:
                    continue
                backup = AgentBackup.from_dict(meta_data.get("backup", meta_data))
                ccu_filename = meta_data.get("ccu_backup_filename")
                if ccu_filename and not is_valid_backup_filename(filename=ccu_filename):
                    _LOGGER.warning("Ignoring backup metadata %s: it names no file of this directory", meta_path)
                elif ccu_filename and (self._backup_dir / ccu_filename).exists():
                    backups[backup.backup_id] = _StoredBackup(
                        backup=backup, ccu_filename=ccu_filename, meta_path=meta_path
                    )
                else:
                    _LOGGER.warning("No CCU backup file for metadata %s, removing metadata", meta_path)
                    meta_path.unlink(missing_ok=True)
            except Exception as err:  # noqa: BLE001 — one unreadable record must not hide the others
                _LOGGER.warning("Unable to read backup metadata %s: %s", meta_path, err)
        return backups
