"""Track the entities a config entry is adding, so an unload does not overlook one."""

from __future__ import annotations

import asyncio
from collections.abc import Iterable
import logging
from typing import Final

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback, async_get_current_platform
from homeassistant.util.hass_dict import HassKey

_LOGGER = logging.getLogger(__name__)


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


_DATA_ENTITY_ADDS: HassKey[dict[str, EntityAdds]] = HassKey("homematicip_local_entity_adds")


@callback
def async_create_entity_adds(*, hass: HomeAssistant, entry: ConfigEntry) -> EntityAdds:
    """Create the tracker for a setup of the entry; replaces the one of the previous setup."""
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
