"""
Create and add the entities of a config entry.

Every platform goes through here, so that one data point an entity cannot be built for
does not cost the others theirs, an unload overlooks no entity that is still being added,
and an entity another entry has registered stays with that entry.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Iterable
import contextlib
import logging
from typing import Final

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback, async_get_current_platform
from homeassistant.util.hass_dict import HassKey

from .const import BACKEND_LOOM, CONF_BACKEND, CONF_LOOM_PORT, DOMAIN
from .support import async_delete_issues, get_issue_id

_LOGGER = logging.getLogger(__name__)

_ISSUE_TYPE_OTHER_ENTRY: Final = "entities_of_other_entry"
_MAX_LISTED_ENTITIES: Final = 10


def _describe_data_point(*, data_point: object) -> str:
    """Return a name for the log, also for a data point that fails on being read."""
    with contextlib.suppress(Exception):
        return str(getattr(data_point, "full_name", None) or getattr(data_point, "unique_id", None) or data_point)
    return type(data_point).__name__


@callback
def async_create_entities[DataPointT, EntityT: Entity](
    *, data_points: Iterable[DataPointT], create: Callable[[DataPointT], EntityT | None]
) -> list[EntityT]:
    """
    Return the entities ``create`` builds, without those of data points it returns None for.

    Each entity is built on its own: a data point it fails for is logged and left out.
    """
    entities: list[EntityT] = []
    for data_point in data_points:
        try:
            entity = create(data_point)
        except Exception:
            _LOGGER.exception("Creating the entity for %s failed", _describe_data_point(data_point=data_point))
            continue
        if entity is not None:
            entities.append(entity)
    return entities


def _get_daemon_address(*, entry: ConfigEntry) -> tuple[str, int | None] | None:
    """Return the address of the openccu-loom daemon the entry uses, None for any other entry."""
    if entry.data.get(CONF_BACKEND) != BACKEND_LOOM or not (host := entry.data.get(CONF_HOST)):
        return None
    return str(host).lower(), entry.data.get(CONF_LOOM_PORT)


class EntityAdds:
    """
    The running entity adds of one config entry.

    A platform adds its entities one after the other and waits for the initial value of
    each. Home Assistant removes, on unload, the entities a platform holds at that moment;
    one added afterwards stays until the next restart, bound to the stopped central, and
    every successor is refused with "does not generate unique IDs".
    """

    def __init__(self, *, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the tracker."""
        self._hass: Final = hass
        self._entry: Final = entry
        self._tasks: Final[set[asyncio.Task[None]]] = set()
        self._platforms_ready = False
        self._closed = False
        self._other_entry_entities: Final[dict[str, set[str]]] = {}

    async def async_cancel(self) -> None:
        """Stop adding entities; to be awaited before the platforms are unloaded."""
        self._closed = True
        if not (tasks := tuple(self._tasks)):
            return
        _LOGGER.debug("Cancelling %i running entity adds of %s", len(tasks), self._entry.title)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    @callback
    def async_platforms_ready(self) -> None:
        """
        Track the adds from now on.

        Home Assistant itself waits for the adds of a platform that is still being set up,
        so until then they go its regular way.
        """
        self._platforms_ready = True

    @callback
    def async_wrap(self, *, async_add_entities: AddEntitiesCallback) -> AddEntitiesCallback:
        """Return the add callback of the current platform with its adds tracked."""
        platform = async_get_current_platform()

        @callback
        def async_add(new_entities: Iterable[Entity], update_before_add: bool = False) -> None:
            """Add entities, unless the entry is unloading."""
            if self._closed:
                return
            new_entities = self._async_without_entities_of_other_entries(
                platform_domain=platform.domain, entities=new_entities
            )
            if not self._platforms_ready:
                async_add_entities(new_entities, update_before_add)
                return
            task = self._entry.async_create_task(
                self._hass,
                platform.async_add_entities(list(new_entities), update_before_add=update_before_add),
                f"homematicip_local add entities {platform.domain}",
            )
            if not task.done():
                self._tasks.add(task)
                task.add_done_callback(self._tasks.discard)

        return async_add

    @callback
    def _async_report_entities_of_other_entry(self, *, other_entry: ConfigEntry) -> None:
        """Raise the repair that names the entities left out because of the other entry."""
        entity_ids = sorted(self._other_entry_entities[other_entry.entry_id])
        lines = [f"- `{entity_id}`" for entity_id in entity_ids[:_MAX_LISTED_ENTITIES]]
        if len(entity_ids) > _MAX_LISTED_ENTITIES:
            lines.append("- …")
        ir.async_create_issue(
            hass=self._hass,
            domain=DOMAIN,
            config_entry_id=self._entry.entry_id,
            issue_id=get_issue_id(
                entry_id=self._entry.entry_id,
                issue_type=_ISSUE_TYPE_OTHER_ENTRY,
                interface_id=other_entry.entry_id,
            ),
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="entities_of_other_entry",
            translation_placeholders={
                "name": self._entry.title,
                "other_name": other_entry.title,
                "count": str(len(entity_ids)),
                "entities": "\n".join(lines),
            },
        )

    @callback
    def _async_without_entities_of_other_entries(
        self, *, platform_domain: str, entities: Iterable[Entity]
    ) -> list[Entity]:
        """
        Return the entities without those another entry has registered.

        The unique ids of device entities carry no reference to the entry. Home Assistant
        hands a registered entity to whichever entry adds it first after a start, with its
        entity_id and everything built on it. Entries on the same daemon are left alone: it
        announces its alarm zones to every one of them.
        """
        entity_registry = er.async_get(self._hass)
        daemon_address = _get_daemon_address(entry=self._entry)
        own_entities: list[Entity] = []
        reported: dict[str, ConfigEntry] = {}
        for entity in entities:
            if (
                (unique_id := entity.unique_id) is not None
                and (entity_id := entity_registry.async_get_entity_id(platform_domain, DOMAIN, unique_id)) is not None
                and (registry_entry := entity_registry.async_get(entity_id)) is not None
                and (other_entry_id := registry_entry.config_entry_id) not in (None, self._entry.entry_id)
                and (other_entry := self._hass.config_entries.async_get_entry(other_entry_id)) is not None
                and (daemon_address is None or daemon_address != _get_daemon_address(entry=other_entry))
            ):
                self._other_entry_entities.setdefault(other_entry.entry_id, set()).add(entity_id)
                reported[other_entry.entry_id] = other_entry
                continue
            own_entities.append(entity)
        for other_entry in reported.values():
            _LOGGER.warning(
                "Entities announced by %s are registered by %s and stay there", self._entry.title, other_entry.title
            )
            self._async_report_entities_of_other_entry(other_entry=other_entry)
        return own_entities


_DATA_ENTITY_ADDS: HassKey[dict[str, EntityAdds]] = HassKey("homematicip_local_entity_adds")


@callback
def async_create_entity_adds(*, hass: HomeAssistant, entry: ConfigEntry) -> EntityAdds:
    """Create the tracker for a setup of the entry; replaces the one of the previous setup."""
    # A repair that still applies is raised again while the entities are added.
    async_delete_issues(hass=hass, entry_id=entry.entry_id, issue_types=(_ISSUE_TYPE_OTHER_ENTRY,))
    entity_adds = EntityAdds(hass=hass, entry=entry)
    hass.data.setdefault(_DATA_ENTITY_ADDS, {})[entry.entry_id] = entity_adds
    return entity_adds


@callback
def async_track_entity_adds(
    *, hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> AddEntitiesCallback:
    """Return the add callback a platform must use; the given one if the entry has no tracker."""
    if (entity_adds := hass.data.get(_DATA_ENTITY_ADDS, {}).get(entry.entry_id)) is None:
        return async_add_entities
    return entity_adds.async_wrap(async_add_entities=async_add_entities)


async def async_cancel_entity_adds(*, hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Stop adding entities for the entry and drop its tracker."""
    if (entity_adds := hass.data.get(_DATA_ENTITY_ADDS, {}).pop(entry.entry_id, None)) is not None:
        await entity_adds.async_cancel()
