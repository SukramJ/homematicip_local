"""
Keep the event entities of CUxD devices when the key of their event group changes.

CUxD hands out the same addresses on every CCU, so the key of an event group
needs the central id. aiohomematic and the openccu-loom daemon left it out at
first, and two CCUs shared one set of event entities (#1530).
"""

from __future__ import annotations

from collections.abc import Iterable
import logging
import re
from typing import Final

from aiohomematic.interfaces import ChannelEventGroupProtocol
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_RESTORED
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN

_LOGGER: Final = logging.getLogger(__name__)

# The key of a CUxD event group in every form it had:
#   [loom_]event_group_<kind>_cux…                without the central id
#   [loom_]event_group_<kind>_<central-id>_cux…   the current one
#   [loom_]<central-id>_event_group_<kind>_cux…   written by versions up to 2.14.0b9 (#1480)
_CUXD_EVENT_GROUP_KEY: Final = re.compile(
    rf"^{DOMAIN}_(?:.+_)?event_group_(?P<kind>keypress|impulse|device_error)_(?:.+_)?(?P<channel>cux\d{{7}}(?:_\d+)?)$"
)


def _get_cuxd_event_channel(*, unique_id: str) -> tuple[str, str] | None:
    """Return kind and channel of a CUxD event entity, or ``None`` for any other entity."""
    if (match := _CUXD_EVENT_GROUP_KEY.match(unique_id)) is None:
        return None
    return match["kind"], match["channel"]


def _is_running(*, hass: HomeAssistant, entity_entry: er.RegistryEntry) -> bool:
    """Return if the entity is loaded, and not just known from the registry."""
    return (state := hass.states.get(entity_entry.entity_id)) is not None and not state.attributes.get(ATTR_RESTORED)


@callback
def async_adopt_cuxd_event_entities(
    *, hass: HomeAssistant, entry: ConfigEntry, event_groups: Iterable[ChannelEventGroupProtocol]
) -> tuple[ChannelEventGroupProtocol, ...]:
    """
    Move the registered entities onto the keys their groups declare and return the groups to create.

    The declared key decides, not the version of this integration: on the openccu-loom
    backend it comes from the daemon, which is updated independently. Where several
    entities of the entry stand for one channel, the oldest enabled one is kept.

    A group whose entity is running under another key is left out. That happens when the
    daemon is updated meanwhile; the entity goes on working and moves with the next setup.
    """
    entity_registry = er.async_get(hass)
    registered: dict[tuple[str, str], list[er.RegistryEntry]] = {}
    for entity_entry in er.async_entries_for_config_entry(entity_registry, entry.entry_id):
        if (
            entity_entry.domain == "event"
            and (channel := _get_cuxd_event_channel(unique_id=entity_entry.unique_id)) is not None
        ):
            registered.setdefault(channel, []).append(entity_entry)

    groups_to_create: list[ChannelEventGroupProtocol] = []
    for event_group in event_groups:
        unique_id = f"{DOMAIN}_{event_group.unique_id}"
        channel = _get_cuxd_event_channel(unique_id=unique_id)
        claimants = registered.get(channel, []) if channel is not None else []
        if any(
            claimant.unique_id != unique_id and _is_running(hass=hass, entity_entry=claimant) for claimant in claimants
        ):
            _LOGGER.debug("Keeping the running event entity of %s until the next setup", unique_id)
            continue
        groups_to_create.append(event_group)
        if not claimants or _is_held_by_other_entry(entity_registry=entity_registry, entry=entry, unique_id=unique_id):
            continue
        survivor, *duplicates = sorted(claimants, key=lambda claimant: (claimant.disabled, claimant.created_at))
        for duplicate in duplicates:
            _LOGGER.warning(
                "Removing duplicate %s so %s can take over its unique_id %s",
                duplicate.entity_id,
                survivor.entity_id,
                unique_id,
            )
            entity_registry.async_remove(duplicate.entity_id)
        if survivor.unique_id != unique_id:
            _LOGGER.info("Moving CUxD event entity: %s -> %s", survivor.unique_id, unique_id)
            entity_registry.async_update_entity(survivor.entity_id, new_unique_id=unique_id)
    return tuple(groups_to_create)


def _is_held_by_other_entry(*, entity_registry: er.EntityRegistry, entry: ConfigEntry, unique_id: str) -> bool:
    """Return if an entity of another entry, a CCU with the same CUxD address, holds the key."""
    return (
        (entity_id := entity_registry.async_get_entity_id("event", DOMAIN, unique_id)) is not None
        and (holder := entity_registry.async_get(entity_id)) is not None
        and holder.config_entry_id != entry.entry_id
    )
