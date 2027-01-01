"""Test that the current code takes over what release 2.8.0 left behind."""

from __future__ import annotations

from datetime import timedelta
import json
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from aiohomematic_test_support import factory as support_factory
from aiohomematic_test_support.mock import SessionPlayer
from custom_components.homematicip_local.const import DOMAIN, ENTRY_MINOR_VERSION, ENTRY_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

from tests.helper import Factory

_RELEASE: dict[str, Any] = json.loads(
    (Path(__file__).parent / "fixtures" / "release_2_8_0.json").read_text(encoding="utf-8")
)
# The serial the mocked CCU reports today; the session of 2.8.0 had another one.
_SERIAL = "NAX2313663"
_DEVICES = {"VCU7883968": "HmIP-BSL.json", "VCU7462146": "HmIP-BWTH.json", "VCU8911159": "HmIP-RC8.json"}


@pytest.fixture
def load_registries() -> bool:
    """Leave the registries to the test, which fills the storage first."""
    return False


async def test_every_entity_and_device_is_kept(
    hass: HomeAssistant, hass_storage: dict[str, Any], session_player_from_full_session_ccu: SessionPlayer
) -> None:
    """Each entity keeps its registry entry and its entity_id, is bound to a live entity, and no device is doubled."""
    for name in ("device", "entity"):
        key = f"core.{name}_registry"
        version, minor_version = _RELEASE["versions"][name]
        hass_storage[key] = {
            "version": version,
            "minor_version": minor_version,
            "key": key,
            "data": _RELEASE["registries"][name],
        }
    dr.async_setup(hass)
    await dr.async_load(hass)
    await er.async_load(hass)
    device_registry, entity_registry = dr.async_get(hass), er.async_get(hass)
    old = {entity["id"]: entity["entity_id"] for entity in _RELEASE["registries"]["entity"]["entities"]}
    assert len(entity_registry.entities) == len(old)

    data = _RELEASE["entry"]
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=_SERIAL,
        **{key: data[key] for key in ("data", "entry_id", "minor_version", "title", "version")},
    )
    create_config = support_factory.CentralConfig
    with patch.object(
        support_factory,
        "CentralConfig",
        lambda **kwargs: create_config(**{**kwargs, "central_id": _SERIAL.lower()}),
    ):
        await Factory(
            hass=hass, mock_config_entry=entry, player=session_player_from_full_session_ccu
        ).setup_environment(_DEVICES)
    await hass.async_block_till_done()
    # The system variables and programs move onto their id a minute after the start.
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=61), fire_all=True)
    await hass.async_block_till_done()

    assert (entry.version, entry.minor_version) == (ENTRY_VERSION, ENTRY_MINOR_VERSION)
    now = {entity.id: entity.entity_id for entity in entity_registry.entities.values()}
    assert {entity_id: now.get(registry_id) for registry_id, entity_id in old.items()} == {
        entity_id: entity_id for entity_id in old.values()
    }
    # Home Assistant shows an entry without an entity behind it as restored.
    assert [
        entity_id
        for entity_id in old.values()
        if (state := hass.states.get(entity_id)) is None or state.attributes.get("restored")
    ] == ["button.centraltest_create_backup"]  # the mocked CCU is no OpenCCU any more, and only that makes backups
    devices = {device.id for device in dr.async_entries_for_config_entry(device_registry, entry.entry_id)}
    children = {child.id for child in dr.async_child_entries_for_config_entry(device_registry, entry.entry_id)}
    assert devices | children == {device["id"] for device in _RELEASE["registries"]["device"]["devices"]}

    await hass.config_entries.async_unload(entry.entry_id)
    # Run the timers that are still waiting, such as the debounced ones of Home Assistant.
    for hours in (1, 2):
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(hours=hours), fire_all=True)
        await hass.async_block_till_done()
