"""Tests for two config entries that announce an entity with the same unique id."""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from aiohomematic.const import DataPointCategory
from custom_components.homematicip_local.const import BACKEND_LOOM, CONF_BACKEND, CONF_LOOM_PORT, DOMAIN
from custom_components.homematicip_local.control_unit import signal_new_data_point
from custom_components.homematicip_local.entity_adds import async_create_entity_adds
from homeassistant.components.lock import LockEntity
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send

_ENTITY_ID = "lock.front_door"
_UNIQUE_ID = f"{DOMAIN}_front_door"


class _Lock(LockEntity):
    """A lock named after its data point."""

    _attr_is_locked = True
    _attr_should_poll = False

    def __init__(self, *, control_unit: Any, data_point: str) -> None:
        """Initialize the lock."""
        self._attr_unique_id = f"{DOMAIN}_{data_point}"
        self.entity_id = f"lock.{data_point}"


def _other_entry(hass: HomeAssistant, **data: Any) -> MockConfigEntry:
    """Return a second entry of this integration that is not loaded."""
    entry = MockConfigEntry(domain=DOMAIN, title="Other CCU", data=data)
    entry.add_to_hass(hass)
    return entry


async def _announce(hass: HomeAssistant, entry: MockConfigEntry, *data_points: str) -> None:
    """Announce locks to the lock platform of the entry."""
    with patch("custom_components.homematicip_local.lock.AioHomematicLock", _Lock):
        async_dispatcher_send(
            hass, signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.LOCK), data_points
        )
        await hass.async_block_till_done()


def _conflicts(hass: HomeAssistant) -> list[ir.IssueEntry]:
    """Return the repairs about entities of another entry."""
    return [issue for issue in ir.async_get(hass).issues.values() if issue.translation_key == "entities_of_other_entry"]


async def test_entity_of_another_entry_stays_with_it(
    hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry
) -> None:
    """An entry that loads first does not get the entity another entry has registered."""
    registry = er.async_get(hass)
    other = _other_entry(hass, **{CONF_HOST: "192.0.2.7"})
    registry.async_get_or_create(
        "lock", DOMAIN, _UNIQUE_ID, config_entry=other, suggested_object_id="front_door", original_name="Front door"
    )

    await _announce(hass, mock_loaded_config_entry, "front_door", "back_door")

    assert registry.async_get(_ENTITY_ID).config_entry_id == other.entry_id
    assert hass.states.get(_ENTITY_ID) is None
    assert hass.states.get("lock.back_door") is not None
    (issue,) = _conflicts(hass)
    assert issue.translation_placeholders == {
        "name": mock_loaded_config_entry.title,
        "other_name": "Other CCU",
        "count": "1",
        "entities": f"- `{_ENTITY_ID}`",
    }


async def test_repair_collects_the_entities_and_ends_with_the_next_setup(
    hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry
) -> None:
    """One repair names what was left out; every setup starts without it."""
    registry = er.async_get(hass)
    other = _other_entry(hass, **{CONF_HOST: "192.0.2.7"})
    names = [f"lock_{number:02}" for number in range(12)]
    for name in names:
        registry.async_get_or_create("lock", DOMAIN, f"{DOMAIN}_{name}", config_entry=other, suggested_object_id=name)

    await _announce(hass, mock_loaded_config_entry, *names[:2])
    await _announce(hass, mock_loaded_config_entry, *names[2:])

    (issue,) = _conflicts(hass)
    assert issue.translation_placeholders["count"] == "12"
    assert issue.translation_placeholders["entities"].splitlines() == [
        *(f"- `lock.{name}`" for name in names[:10]),
        "- …",
    ]

    async_create_entity_adds(hass=hass, entry=mock_loaded_config_entry)
    assert _conflicts(hass) == []


async def test_own_and_orphaned_entities_are_added(
    hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry
) -> None:
    """The entity of this entry, or of none, is added as before."""
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "lock", DOMAIN, _UNIQUE_ID, config_entry=mock_loaded_config_entry, suggested_object_id="front_door"
    )
    registry.async_get_or_create("lock", DOMAIN, f"{DOMAIN}_back_door", suggested_object_id="back_door")

    await _announce(hass, mock_loaded_config_entry, "front_door", "back_door")

    assert hass.states.get(_ENTITY_ID) is not None
    assert hass.states.get("lock.back_door") is not None
    assert _conflicts(hass) == []


@pytest.mark.parametrize(("port", "shared"), [(8080, True), (8081, False)])
async def test_entries_of_one_daemon_share_its_entities(
    hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry, port: int, shared: bool
) -> None:
    """Two CCUs behind one daemon announce the same alarm zones; that is no conflict."""
    data = {CONF_BACKEND: BACKEND_LOOM, CONF_HOST: "192.0.2.7", CONF_LOOM_PORT: 8080}
    # Not async_update_entry: its listener would reload the mocked entry for real.
    object.__setattr__(mock_loaded_config_entry, "data", data)
    other = _other_entry(hass, **{**data, CONF_LOOM_PORT: port})
    er.async_get(hass).async_get_or_create(
        "lock", DOMAIN, _UNIQUE_ID, config_entry=other, suggested_object_id="front_door"
    )

    await _announce(hass, mock_loaded_config_entry, "front_door")

    assert (hass.states.get(_ENTITY_ID) is not None) is shared
    assert (_conflicts(hass) == []) is shared
