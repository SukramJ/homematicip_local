"""
Keep an openccu-loom entry bound to its daemon central when the CCU serial changes.

A loom entry names its CCU by serial: the entry's ``unique_id`` is matched
against the serials the daemon reports. Removing a central in openccu-loom and
adding it again gives it a new key anchor (openccu-loom ADR 0096), and the
entry's serial then matches nothing: the entities go on working, but the device
editor cannot name the central of its calls (#1506).

A daemon with exactly one central leaves no question which one is meant, so the
entry takes over its serial, as a direct-CCU entry does on a radio-module swap.
Anything else raises a repair issue instead of guessing.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any, Final, cast

from aiohomematic.exceptions import BaseHomematicException
from homeassistant.config_entries import SOURCE_IGNORE, ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import BACKEND_LOOM, CONF_BACKEND, CONF_INSTANCE_NAME, CONF_LOOM_PORT, CONF_LOOM_TOKEN, DOMAIN
from .control_unit import get_tls_settings, signal_central_state_changed
from .support import plain_text

if TYPE_CHECKING:
    from openccu_loom_client.compat.aiohomematic.central.adapter import LoomCentralAdapter

    from .control_unit import ControlUnit

_LOGGER: Final = logging.getLogger(__name__)

_LOOM_KEY_PREFIX: Final = f"{DOMAIN}_loom_"
_EVENT_GROUP_PREFIX: Final = "event_group_"
_ISSUE_KEY: Final = "loom_central_unresolved"


def loom_central_issue_id(*, entry_id: str) -> str:
    """Return the id of the repair issue for an entry whose serial no daemon central carries."""
    return f"{entry_id}_{_ISSUE_KEY}"


def reanchored_loom_unique_id(unique_id: str, *, old_suffix: str, new_suffix: str) -> str | None:
    """
    Move a loom ``unique_id`` from one serial suffix onto another, or return ``None``.

    The serial leads the key (``loom_<serial>_sysvar_…``), except in the event
    group of a virtual remote or a CUxD device, which carries it after the event type
    (``loom_event_group_<type>_<serial>_<channel>``). Keys of ordinary devices
    carry no serial and return ``None``.
    """
    if not old_suffix or old_suffix == new_suffix or not unique_id.startswith(_LOOM_KEY_PREFIX):
        return None
    key = unique_id[len(_LOOM_KEY_PREFIX) :]
    if key.startswith(f"{old_suffix}_"):
        return f"{_LOOM_KEY_PREFIX}{new_suffix}{key[len(old_suffix) :]}"
    if key.startswith(_EVENT_GROUP_PREFIX) and (slot := f"_{old_suffix}_") in key:
        return f"{_LOOM_KEY_PREFIX}{key.replace(slot, f'_{new_suffix}_', 1)}"
    return None


@callback
def async_follow_loom_serial(*, hass: HomeAssistant, entry: ConfigEntry[ControlUnit]) -> None:
    """
    Check a loom entry's serial against the daemon now and after every state change of its central.

    A direct-CCU entry is left alone; it compares serials when it connects.
    """
    if entry.data.get(CONF_BACKEND) != BACKEND_LOOM:
        return

    @callback
    def check() -> None:
        _ = entry.async_create_background_task(
            hass, async_align_loom_serial(hass=hass, entry=entry), name="homematicip_local loom serial check"
        )

    entry.async_on_unload(async_dispatcher_connect(hass, signal_central_state_changed(entry_id=entry.entry_id), check))
    check()


async def async_align_loom_serial(*, hass: HomeAssistant, entry: ConfigEntry[ControlUnit]) -> None:
    """
    Take over the serial of the daemon's only central when the entry's matches none.

    Updating the entry's ``unique_id`` runs its update listener, which reloads
    the entry onto the new serial. A daemon that cannot be asked, or that
    reports a central without a serial (still connecting, or a token that may
    not read it), changes nothing; the next state change asks again.
    """
    from openccu_loom_client import LoomEditorCentralUnresolvedError  # noqa: PLC0415  # pylint: disable=import-outside-toplevel
    from openccu_loom_client.exceptions import BaseLoomException  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

    if not (old_serial := entry.unique_id):
        return
    issue_id = loom_central_issue_id(entry_id=entry.entry_id)
    try:
        await cast("LoomCentralAdapter", entry.runtime_data.central).editor.resolve_central(serial=old_serial)
    except LoomEditorCentralUnresolvedError:
        pass
    except BaseLoomException as err:
        _LOGGER.debug("Could not check the CCU serial of %s: %s", entry.title, err)
        return
    else:
        ir.async_delete_issue(hass=hass, domain=DOMAIN, issue_id=issue_id)
        return

    try:
        ccus = await _async_list_ccus(hass=hass, entry=entry)
    except BaseHomematicException as err:
        _LOGGER.debug("Could not list the centrals of %s: %s", entry.title, err)
        return
    serials = {str(ccu["name"]): str(ccu.get("key_serial") or ccu.get("serial") or "") for ccu in ccus}
    if not serials or not all(serials.values()) or entry.unique_id != old_serial:
        return

    new_serial = next(iter(serials.values()))
    if len(serials) > 1 or _is_taken(hass=hass, entry=entry, serial=new_serial):
        ir.async_create_issue(
            hass=hass,
            domain=DOMAIN,
            config_entry_id=entry.entry_id,
            issue_id=issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=_ISSUE_KEY,
            translation_placeholders={
                "instance_name": str(entry.data.get(CONF_INSTANCE_NAME, entry.title)),
                "serial": old_serial,
                "centrals": "\n".join(
                    f"- {plain_text(text=name)} ({plain_text(text=serial)})" for name, serial in serials.items()
                ),
            },
        )
        return

    _LOGGER.warning(
        "The CCU serial of %s changed in openccu-loom (%s -> %s); updating the entry and reloading",
        entry.title,
        old_serial,
        new_serial,
    )
    ir.async_delete_issue(hass=hass, domain=DOMAIN, issue_id=issue_id)
    # A dismissed discovery card holds the serial as its unique_id; Home Assistant
    # drops it when the CCU is set up, and this entry is that setup.
    for ignored in hass.config_entries.async_entries(DOMAIN):
        if ignored.source == SOURCE_IGNORE and ignored.unique_id == new_serial:
            await hass.config_entries.async_remove(ignored.entry_id)
    _async_reanchor_entities(hass=hass, entry=entry, old_serial=old_serial, new_serial=new_serial)
    hass.config_entries.async_update_entry(entry, unique_id=new_serial)


async def _async_list_ccus(*, hass: HomeAssistant, entry: ConfigEntry[ControlUnit]) -> list[dict[str, Any]]:
    """Return the daemon's centrals, asked with the connection data of the running entry."""
    from .config_flow import _async_loom_list_ccus  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

    data = entry.data
    tls_settings = get_tls_settings(data=data)
    return await _async_loom_list_ccus(
        hass,
        host=data[CONF_HOST],
        port=data.get(CONF_LOOM_PORT),
        tls=tls_settings.tls,
        verify_tls=tls_settings.verify_tls,
        token=data.get(CONF_LOOM_TOKEN),
        base_path=None,
        box=dict(data),
    )


@callback
def _async_reanchor_entities(
    *, hass: HomeAssistant, entry: ConfigEntry[ControlUnit], old_serial: str, new_serial: str
) -> None:
    """Move the entry's hub, virtual-remote and CUxD entities onto the new serial, skipping taken keys."""
    entity_registry = er.async_get(hass)
    for entity_entry in er.async_entries_for_config_entry(entity_registry, entry.entry_id):
        new_unique_id = reanchored_loom_unique_id(
            entity_entry.unique_id, old_suffix=old_serial[-10:].lower(), new_suffix=new_serial[-10:].lower()
        )
        if new_unique_id is None:
            continue
        if entity_registry.async_get_entity_id(entity_entry.domain, entity_entry.platform, new_unique_id):
            _LOGGER.debug("Keeping %s, %s is already taken", entity_entry.unique_id, new_unique_id)
            continue
        entity_registry.async_update_entity(entity_entry.entity_id, new_unique_id=new_unique_id)


def _is_taken(*, hass: HomeAssistant, entry: ConfigEntry[ControlUnit], serial: str) -> bool:
    """Return whether another entry carries ``serial``; an ignored discovery card is none."""
    return any(
        other.entry_id != entry.entry_id and (other.unique_id or "").lower() == serial.lower()
        for other in hass.config_entries.async_entries(DOMAIN, include_ignore=False)
    )
