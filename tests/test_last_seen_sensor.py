"""Tests for the openccu-loom per-device "last seen" sensor."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import MagicMock

from custom_components.homematicip_local.backend_types import LOOM_DP_LAST_SEEN
from custom_components.homematicip_local.const import DOMAIN
from custom_components.homematicip_local.sensor import AioHomematicLastSeenSensor
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import EntityCategory

# pylint: disable=protected-access

_UNIQUE_ID = "loom_vcu9_last_seen"
_SEEN = datetime(2026, 12, 13, 8, 0, tzinfo=UTC)


def _mock_dp(
    *, name: str | None = "Zuletzt gesehen", value: datetime | None = _SEEN, available: bool = True
) -> MagicMock:
    """Create a mock LoomDpLastSeen."""
    dp = MagicMock()
    dp.unique_id = _UNIQUE_ID
    dp.configure_mock(name=name)
    dp.value = value
    dp.available = available
    dp.device.room = None
    return dp


def _sensor(dp: MagicMock) -> AioHomematicLastSeenSensor:
    cu = MagicMock()
    cu.device_identifier.return_value = "VCU9@HmIP-RF"
    return AioHomematicLastSeenSensor(control_unit=cu, data_point=dp)


class TestLastSeenSensor:
    """The sensor shows the daemon's time as a disabled diagnostic timestamp."""

    def test_daemon_name_wins(self) -> None:
        assert _sensor(_mock_dp(name="Zuletzt gesehen")).name == "Zuletzt gesehen"

    def test_entity_shape(self) -> None:
        sensor = _sensor(_mock_dp())
        assert sensor.device_class == SensorDeviceClass.TIMESTAMP
        assert sensor.entity_category == EntityCategory.DIAGNOSTIC
        assert sensor.entity_registry_enabled_default is False
        assert sensor._attr_translation_key == "last_seen"
        assert sensor.unique_id == f"{DOMAIN}_{_UNIQUE_ID}"
        assert sensor.device_info is not None
        assert sensor.device_info["identifiers"] == {(DOMAIN, "VCU9@HmIP-RF")}

    def test_loom_class_is_dispatched(self) -> None:
        """With openccu-loom-client installed the dispatch tuple holds its class."""
        from openccu_loom_client.compat.aiohomematic.model.last_seen import LoomDpLastSeen

        assert (LoomDpLastSeen,) == LOOM_DP_LAST_SEEN

    def test_value_and_availability_come_from_the_data_point(self) -> None:
        assert _sensor(_mock_dp()).native_value == _SEEN
        assert _sensor(_mock_dp(value=None)).native_value is None
        assert _sensor(_mock_dp(available=False)).available is False


class TestDispatch:
    """The sensor platform hands a last-seen data point to its own entity class."""

    async def test_last_seen_data_point_gets_the_last_seen_entity(self) -> None:
        from unittest.mock import patch

        from openccu_loom_client.compat.aiohomematic.model.last_seen import LoomDpLastSeen

        from aiohomematic.const import DataPointCategory
        from custom_components.homematicip_local import sensor as sensor_platform

        cu = MagicMock()
        cu.get_new_data_points.return_value = ()
        cu.get_new_hub_data_points.return_value = ()
        cu.device_identifier.return_value = "VCU9@HmIP-RF"
        entry = MagicMock()
        entry.entry_id = "entry"
        entry.runtime_data = cu
        targets: dict[str, object] = {}

        def _connect(*, hass: object, signal: str, target: object) -> MagicMock:
            del hass
            targets[signal] = target
            return MagicMock()

        added: list[object] = []
        with patch.object(sensor_platform, "async_dispatcher_connect", side_effect=_connect):
            await sensor_platform.async_setup_entry(MagicMock(), entry, lambda entities: added.extend(entities))
        signal = sensor_platform.signal_new_data_point(entry_id="entry", platform=DataPointCategory.SENSOR)
        dp = MagicMock(spec=LoomDpLastSeen)
        dp.unique_id = _UNIQUE_ID
        targets[signal](data_points=(dp,))  # type: ignore[operator]
        assert [type(entity) for entity in added] == [AioHomematicLastSeenSensor]
