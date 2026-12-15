"""Tests for the openccu-loom per-device "last seen" sensor."""

from __future__ import annotations

from collections.abc import Generator
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

from openccu_loom_client.compat.aiohomematic.model.last_seen import LAST_SEEN_NAME_KEY, LoomDpLastSeen
import pytest

from aiohomematic.const import DataPointCategory
from custom_components.homematicip_local import HAHM_VERSION
from custom_components.homematicip_local.const import DOMAIN
from custom_components.homematicip_local.control_unit import signal_new_data_point
from custom_components.homematicip_local.sensor import AioHomematicLastSeenSensor
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send

# pylint: disable=protected-access

_SEEN = datetime(2026, 12, 15, 9, 30, tzinfo=UTC)


@pytest.fixture(autouse=True)
def patch_aiohomematic_version() -> Generator[None]:
    """Patch the aiohomematic version check for all tests in this module."""
    with patch(
        "custom_components.homematicip_local.get_aiohomematic_version",
        return_value=HAHM_VERSION,
    ):
        yield


def _last_seen_dp(*, daemon_name: str | None = "Zuletzt gesehen") -> LoomDpLastSeen:
    """Return a real LoomDpLastSeen over a mock device and store."""
    device = MagicMock()
    device.configure_mock(name="Bücherregal")
    device.address = "00021BE9957782"
    device.available = True
    device.last_refreshed = _SEEN
    device.room = None
    store = MagicMock()
    store.serial_suffix = "abc123"
    store.entity_names = {LAST_SEEN_NAME_KEY: daemon_name} if daemon_name else {}
    return LoomDpLastSeen(device=device, store=store)


@pytest.mark.asyncio
async def test_sensor_announce_creates_last_seen_entity(
    hass: HomeAssistant,
    mock_control_unit: MagicMock,
    mock_loaded_config_entry,
) -> None:
    """A last-seen data point in the sensor announce becomes a disabled diagnostic timestamp entity."""
    mock_control_unit.device_identifier.return_value = "LOOM_00021BE9957782"
    dp = _last_seen_dp()

    async_dispatcher_send(
        hass,
        signal_new_data_point(entry_id=mock_loaded_config_entry.entry_id, platform=DataPointCategory.SENSOR),
        (dp,),
    )
    await hass.async_block_till_done()

    entry = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}_{dp.unique_id}")
    assert entry is not None, "the last-seen data point produced no entity"
    reg = er.async_get(hass).async_get(entry)
    assert reg is not None
    assert reg.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert reg.entity_category is EntityCategory.DIAGNOSTIC
    assert reg.original_device_class == SensorDeviceClass.TIMESTAMP


def test_last_seen_sensor_reads_the_device_time() -> None:
    """The value is the device's last_refreshed, the availability the device's."""
    dp = _last_seen_dp()
    sensor = AioHomematicLastSeenSensor(control_unit=MagicMock(), data_point=dp)

    assert sensor.native_value == _SEEN
    assert sensor.available is True
    assert sensor.device_class == SensorDeviceClass.TIMESTAMP
    assert sensor.entity_registry_enabled_default is False


def test_last_seen_sensor_name_prefers_the_daemon_label() -> None:
    """The daemon's catalogue label names the entity; without it the local translation does."""
    named = AioHomematicLastSeenSensor(control_unit=MagicMock(), data_point=_last_seen_dp())
    assert named.name == "Zuletzt gesehen"

    unnamed = AioHomematicLastSeenSensor(control_unit=MagicMock(), data_point=_last_seen_dp(daemon_name=None))
    # Without a daemon label the name is Home Assistant's translation of the key;
    # resolving it needs a platform, so the key is the checkable part here.
    assert unnamed.translation_key == "last_seen"
    with patch("homeassistant.components.sensor.SensorEntity.name", new="Last seen"):
        assert unnamed.name == "Last seen"


@pytest.mark.asyncio
async def test_last_seen_sensor_writes_state_on_push() -> None:
    """A DataPointStateChangedEvent for the data point writes the entity's state."""
    control_unit = MagicMock()
    dp = _last_seen_dp()
    sensor = AioHomematicLastSeenSensor(control_unit=control_unit, data_point=dp)
    group = control_unit.central.event_bus.create_subscription_group.return_value

    await sensor.async_added_to_hass()
    assert dp.is_registered
    kwargs = group.subscribe.call_args.kwargs
    assert kwargs["event_key"] == dp.unique_id

    with patch.object(sensor, "async_write_ha_state") as write:
        kwargs["handler"](event=MagicMock())
    write.assert_called_once()

    await sensor.async_will_remove_from_hass()
    assert not dp.is_registered
    group.unsubscribe_all.assert_called_once()
