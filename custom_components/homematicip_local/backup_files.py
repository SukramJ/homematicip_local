"""Store the backups of a CCU in the backup directory of an entry."""

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import raise_if_invalid_filename

from .const import DOMAIN

if TYPE_CHECKING:
    from aiohomematic.const import BackupData

# An openccu-lite system that encrypts its backups appends ``.age``.
_BACKUP_SUFFIXES: Final = (".sbk.age", ".sbk", ".tar.gz")
# The backup agent keeps its own records next to the backups under this ending.
METADATA_SUFFIX: Final = "_meta.json"
_DIRECTORY_MODE: Final = 0o700
_FILE_MODE: Final = 0o600


def is_valid_backup_filename(*, filename: Any) -> bool:
    """Return whether a backup name is a plain file name inside the backup directory."""
    if not isinstance(filename, str) or not filename.isprintable():
        return False
    if not filename or filename.startswith(".") or filename.endswith(METADATA_SUFFIX):
        return False
    try:
        raise_if_invalid_filename(filename)
    except ValueError:
        return False
    return True


def _split_suffix(*, filename: str) -> tuple[str, str]:
    """Split a file name in front of its ending; the version in the name holds dots as well."""
    for suffix in _BACKUP_SUFFIXES:
        if filename.lower().endswith(suffix):
            return filename[: -len(suffix)], filename[-len(suffix) :]
    return filename, ""


def _create_file(*, path: Path) -> int | None:
    """Create a file for its owner only, None when there is one of that name."""
    try:
        return os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), _FILE_MODE)
    except FileExistsError:
        return None


def _save_backup(*, directory: Path, filename: str, content: bytes) -> Path:
    """Write a backup under a name no other file has, readable for the owner only."""
    directory.mkdir(mode=_DIRECTORY_MODE, parents=True, exist_ok=True)
    stem, suffix = _split_suffix(filename=filename)
    path = directory / filename
    number = 1
    while (descriptor := _create_file(path=path)) is None:
        number += 1
        path = directory / f"{stem}_{number}{suffix}"
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(content)
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return path


async def async_save_backup(*, hass: HomeAssistant, directory: str | Path, backup_data: BackupData) -> Path:
    """
    Save a downloaded backup and return its path.

    The name comes from the backend. It is taken only when it is a plain file name,
    and gets a number when the directory holds a file of that name already.
    """
    if not is_valid_backup_filename(filename=backup_data.filename):
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="backup_filename_invalid")

    def _save() -> Path:
        return _save_backup(directory=Path(directory), filename=backup_data.filename, content=backup_data.content)

    return await hass.async_add_executor_job(_save)
