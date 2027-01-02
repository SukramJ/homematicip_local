"""Tests for the unique ids of the event entities of CUxD devices (#1480, #1530)."""

from __future__ import annotations

from collections.abc import Iterable
from types import SimpleNamespace
from typing import Any, Final
from unittest.mock import patch

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry

from aiohomematic.const import DataPointCategory, DeviceTriggerEventType
from custom_components.homematicip_local.const import DOMAIN
from custom_components.homematicip_local.control_unit import signal_new_data_point
from custom_components.homematicip_local.cuxd_event_keys import async_adopt_cuxd_event_entities
from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send

_CENTRAL: Final = "11a0001234"
_OTHER_CENTRAL: Final = "11a0005678"
_BACKENDS = pytest.mark.parametrize("namespace", ["", "loom_"], ids=["ccu", "loom"])


def _bare(*, namespace: str = "", channel_no: int = 1) -> str:
    """Return the key without the central id, as declared up to aiohomematic 2026.12."""
    return f"{namespace}event_group_keypress_cux2801001_{channel_no}"


def _scoped(*, namespace: str = "", central: str = _CENTRAL, channel_no: int = 1) -> str:
    """Return the key with the central id in the channel part."""
    return f"{namespace}event_group_keypress_{central}_cux2801001_{channel_no}"


def _misplaced(*, namespace: str = "", central: str = _CENTRAL) -> str:
    """Return the key that versions up to 2.14.0b9 migrated to."""
    return f"{namespace}{central}_event_group_keypress_cux2801001_1"


def _group(unique_id: str) -> Any:
    """Return an event group as far as the key handling and the platform read it."""
    return SimpleNamespace(unique_id=unique_id, device_trigger_event_type=DeviceTriggerEventType.KEYPRESS)


class _Event(EventEntity):
    """An event entity keyed like the real one."""

    _attr_event_types = ["press_short"]
    _attr_should_poll = False

    def __init__(self, *, control_unit: Any, event_group: Any) -> None:
        """Initialize the event."""
        self._attr_unique_id = f"{DOMAIN}_{event_group.unique_id}"
        self._attr_name = "Remote ch1"


def _register(hass: HomeAssistant, entry: MockConfigEntry, key: str, *, domain: str = "event") -> er.RegistryEntry:
    """Register an entity under a key."""
    return er.async_get(hass).async_get_or_create(
        domain, DOMAIN, f"{DOMAIN}_{key}", suggested_object_id="remote_ch1", config_entry=entry
    )


def _entries(hass: HomeAssistant, entry: MockConfigEntry) -> list[tuple[str, str]]:
    """Return the registry id and the key of every entity of the entry."""
    return [
        (entity.id, entity.unique_id.removeprefix(f"{DOMAIN}_"))
        for entity in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    ]


def _adopt(hass: HomeAssistant, entry: MockConfigEntry, *keys: str) -> list[str]:
    """Run the adoption for groups with these keys and return the keys that go on to the platform."""
    groups: Iterable[Any] = async_adopt_cuxd_event_entities(
        hass=hass, entry=entry, event_groups=tuple(_group(key) for key in keys)
    )
    return [group.unique_id for group in groups]


async def _announce(hass: HomeAssistant, entry: MockConfigEntry, *keys: str) -> None:
    """Announce event groups to the event platform of the entry."""
    with patch("custom_components.homematicip_local.event.AioHomematicEvent", _Event):
        async_dispatcher_send(
            hass,
            signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.EVENT_GROUP),
            tuple(_group(key) for key in keys),
        )
        await hass.async_block_till_done()


@pytest.fixture
def entry(hass: HomeAssistant) -> MockConfigEntry:
    """Return an entry that is not set up."""
    config_entry = MockConfigEntry(domain=DOMAIN, title="CCU")
    config_entry.add_to_hass(hass)
    return config_entry


class TestAdoption:
    """The key the backend declares wins; the entity stays the same."""

    @_BACKENDS
    async def test_a_disabled_entity_does_not_displace_the_enabled_one(
        self, hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory, namespace: str
    ) -> None:
        """A user who disabled the dead original keeps the working entity."""
        original = _register(hass, entry, _misplaced(namespace=namespace))
        er.async_get(hass).async_update_entity(original.entity_id, disabled_by=er.RegistryEntryDisabler.USER)
        freezer.tick(60)
        in_use = _register(hass, entry, _bare(namespace=namespace))

        _adopt(hass, entry, _scoped(namespace=namespace))

        assert _entries(hass, entry) == [(in_use.id, _scoped(namespace=namespace))]

    @_BACKENDS
    async def test_an_old_daemon_keeps_its_key(
        self, hass: HomeAssistant, entry: MockConfigEntry, namespace: str
    ) -> None:
        """A backend that still declares the key without the central id gets it, also after a return to it."""
        entity = _register(hass, entry, _scoped(namespace=namespace))

        _adopt(hass, entry, _bare(namespace=namespace))

        assert _entries(hass, entry) == [(entity.id, _bare(namespace=namespace))]

    @_BACKENDS
    @pytest.mark.parametrize("build", [_bare, _misplaced, _scoped])
    async def test_every_earlier_key_moves_onto_the_declared_one(
        self, hass: HomeAssistant, entry: MockConfigEntry, namespace: str, build: Any
    ) -> None:
        """The entity keeps its registry id, its entity_id and its customisations."""
        entity = _register(hass, entry, build(namespace=namespace))
        er.async_get(hass).async_update_entity(entity.entity_id, name="Door bell")

        assert _adopt(hass, entry, _scoped(namespace=namespace)) == [_scoped(namespace=namespace)]

        assert _entries(hass, entry) == [(entity.id, _scoped(namespace=namespace))]
        assert er.async_get(hass).async_get(entity.entity_id).name == "Door bell"

    async def test_everything_else_is_left_alone(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        """Other channels, kinds, domains and devices keep their entities."""
        kept = [
            _register(hass, entry, _bare(channel_no=2)),
            _register(hass, entry, "event_group_impulse_cux2801001_1"),
            _register(hass, entry, "event_group_keypress_vcu1234567_1"),
            _register(hass, entry, f"event_group_keypress_{_CENTRAL}_bidcos_rf_1"),
            _register(hass, entry, f"{_CENTRAL}_cux2801001_1_state", domain="switch"),
        ]
        before = _entries(hass, entry)

        keys = [_scoped(), "event_group_keypress_vcu1234567_1", f"event_group_keypress_{_CENTRAL}_bidcos_rf_1"]
        assert _adopt(hass, entry, *keys) == keys

        assert len(kept) == len(before)
        assert _entries(hass, entry) == before

    @_BACKENDS
    async def test_repeated_starts_change_nothing(
        self, hass: HomeAssistant, entry: MockConfigEntry, namespace: str
    ) -> None:
        """No start re-keys the entity or creates a second one."""
        entity = _register(hass, entry, _bare(namespace=namespace))

        for _ in range(3):
            _adopt(hass, entry, _scoped(namespace=namespace))
            assert _register(hass, entry, _scoped(namespace=namespace)).id == entity.id

        assert _entries(hass, entry) == [(entity.id, _scoped(namespace=namespace))]

    async def test_the_entity_of_another_ccu_is_not_touched(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        """An old daemon declares one key for two CCUs; it stays with the entry that has it."""
        other = MockConfigEntry(domain=DOMAIN)
        other.add_to_hass(hass)
        foreign = _register(hass, other, _bare())
        own = _register(hass, entry, _misplaced())

        _adopt(hass, entry, _bare())

        assert _entries(hass, other) == [(foreign.id, _bare())]
        assert _entries(hass, entry) == [(own.id, _misplaced())]

    @_BACKENDS
    async def test_the_oldest_of_several_entities_survives(
        self, hass: HomeAssistant, entry: MockConfigEntry, freezer: FrozenDateTimeFactory, namespace: str
    ) -> None:
        """Two misplaced keys occur when the CCU serial changed between two starts."""
        original = _register(hass, entry, _misplaced(namespace=namespace, central="99z0009999"))
        for key in (_misplaced(namespace=namespace), _bare(namespace=namespace), _scoped(namespace=namespace)):
            freezer.tick(60)
            _register(hass, entry, key)

        _adopt(hass, entry, _scoped(namespace=namespace))

        assert _entries(hass, entry) == [(original.id, _scoped(namespace=namespace))]


class TestPlatform:
    """The event platform runs the adoption before it creates the entities."""

    async def test_a_running_entity_is_left_alone_until_the_next_setup(
        self, hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry
    ) -> None:
        """A daemon updated while Home Assistant runs declares new keys for entities that are in use."""
        await _announce(hass, mock_loaded_config_entry, _bare(namespace="loom_"))
        before = _entries(hass, mock_loaded_config_entry)
        assert [key for _, key in before if "cux" in key] == [_bare(namespace="loom_")]

        await _announce(hass, mock_loaded_config_entry, _scoped(namespace="loom_"))

        assert _entries(hass, mock_loaded_config_entry) == before

    async def test_the_entity_survives_the_change_of_its_key(
        self, hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry
    ) -> None:
        """The platform binds the new key to the registered entity instead of creating a second one."""
        entity = _register(hass, mock_loaded_config_entry, _bare())

        await _announce(hass, mock_loaded_config_entry, _scoped())

        assert er.async_get(hass).async_get(entity.entity_id).unique_id == f"{DOMAIN}_{_scoped()}"
        assert hass.states.get(entity.entity_id) is not None

    async def test_two_ccus_with_the_same_cuxd_address(
        self, hass: HomeAssistant, mock_loaded_config_entry: MockConfigEntry
    ) -> None:
        """The entity an earlier version registered for the other CCU does not block the own one (#1530)."""
        other = MockConfigEntry(domain=DOMAIN, title="Other CCU")
        other.add_to_hass(hass)
        foreign = _register(hass, other, _bare())

        await _announce(hass, mock_loaded_config_entry, _scoped())

        registry = er.async_get(hass)
        own_id = registry.async_get_entity_id("event", DOMAIN, f"{DOMAIN}_{_scoped()}")
        assert own_id is not None
        assert hass.states.get(own_id) is not None
        assert registry.async_get(own_id).config_entry_id == mock_loaded_config_entry.entry_id
        assert not [
            issue for issue in ir.async_get(hass).issues.values() if issue.translation_key == "entities_of_other_entry"
        ]

        _adopt(hass, other, _scoped(central=_OTHER_CENTRAL))
        assert _entries(hass, other) == [(foreign.id, _scoped(central=_OTHER_CENTRAL))]
