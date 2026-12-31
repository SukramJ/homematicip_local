"""Tests for building the entities of an announcement one by one."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from aiohomematic.const import DataPointCategory
from custom_components.homematicip_local.control_unit import signal_new_data_point
from custom_components.homematicip_local.entity_adds import async_create_entities
from homeassistant.components.number import NumberEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.entity import Entity

_CLASS_BY_PLATFORM: dict[tuple[str, DataPointCategory], str] = {
    ("binary_sensor", DataPointCategory.BINARY_SENSOR): "AioHomematicBinarySensor",
    ("binary_sensor", DataPointCategory.HUB_BINARY_SENSOR): "AioHomematicSysvarBinarySensor",
    ("climate", DataPointCategory.CLIMATE): "AioHomematicClimate",
    ("light", DataPointCategory.LIGHT): "AioHomematicLight",
    ("lock", DataPointCategory.LOCK): "AioHomematicLock",
    ("number", DataPointCategory.NUMBER): "AioHomematicNumber",
    ("sensor", DataPointCategory.HUB_SENSOR): "AioHomematicSysvarSensor",
    ("sensor", DataPointCategory.SENSOR): "AioHomematicSensor",
    ("siren", DataPointCategory.SIREN): "AioHomematicSiren",
    ("switch", DataPointCategory.SWITCH): "AioHomematicSwitch",
    ("text", DataPointCategory.TEXT): "AioHomematicText",
    ("update", DataPointCategory.UPDATE): "AioHomematicUpdate",
    ("valve", DataPointCategory.VALVE): "AioHomematicValve",
}


class _Entity(Entity):
    """An entity that needs both limits of its data point, as a number does."""

    _attr_should_poll = False

    def __init__(self, *, control_unit: Any, data_point: Any) -> None:
        """Initialize the entity."""
        self._attr_unique_id = data_point.unique_id
        self.limit = data_point.max * 1.0


@pytest.mark.parametrize(("platform", "category"), _CLASS_BY_PLATFORM)
async def test_other_entities_are_added_when_one_cannot_be_built(
    hass: HomeAssistant,
    mock_loaded_config_entry: MockConfigEntry,
    caplog: pytest.LogCaptureFixture,
    platform: str,
    category: DataPointCategory,
) -> None:
    """A data point without a limit costs its own entity, not those announced with it."""
    data_points = (
        SimpleNamespace(unique_id="first", full_name="First", max=1),
        SimpleNamespace(unique_id="second", full_name="Second", max=None),
        SimpleNamespace(unique_id="third", full_name="Third", max=3),
    )
    entity_class = _CLASS_BY_PLATFORM[platform, category]
    with (
        patch(f"custom_components.homematicip_local.{platform}.{entity_class}", _Entity),
        patch("homeassistant.helpers.entity_platform.EntityPlatform.async_add_entities") as add_entities,
    ):
        async_dispatcher_send(
            hass, signal_new_data_point(entry_id=mock_loaded_config_entry.entry_id, platform=category), data_points
        )
        await hass.async_block_till_done()

    ((entities,), _) = add_entities.call_args
    assert [entity.unique_id for entity in entities] == ["first", "third"]
    assert "Creating the entity for Second failed" in caplog.text


async def test_a_data_point_that_fails_on_every_read_is_named_by_its_type(caplog: pytest.LogCaptureFixture) -> None:
    """Naming the data point for the log must not end the loop either."""

    class Broken:
        """A data point no attribute can be read from."""

        @property
        def full_name(self) -> str:
            """Fail like a data point whose device is gone."""
            raise RuntimeError

    def create(data_point: Any) -> NumberEntity:
        raise ValueError(data_point.full_name)

    assert async_create_entities(data_points=(Broken(), Broken()), create=create) == []
    assert caplog.text.count("Creating the entity for Broken failed") == 2


def test_none_leaves_a_data_point_out() -> None:
    """A data point of another entity type is skipped without a log entry."""
    entity = Entity()

    assert async_create_entities(data_points=(1, 2), create=lambda number: entity if number == 2 else None) == [entity]
