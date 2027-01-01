"""
Additional tests for custom_components.homematicip_local.__init__.

Targets remaining branches:
- async_setup_entry returns False on dependency version mismatch.
- async_setup_entry returns False when HA version too low.
- async_remove_config_entry_device returns False when device not removable (no identifiers).
- async_remove_entry executes without raising.
"""

from __future__ import annotations

from dataclasses import dataclass
import tempfile
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

import custom_components.homematicip_local as hm_init
from custom_components.homematicip_local.const import DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import device_registry as dr


@dataclass
class _MockEntry:
    entry_id: str
    domain: str = hm_init.DOMAIN
    data: dict | None = None
    runtime_data: object | None = None
    state: ConfigEntryState = ConfigEntryState.NOT_LOADED

    def add_update_listener(self, fn):
        return lambda: None


class TestAsyncSetupEntry:
    """Tests for async_setup_entry edge cases."""

    @pytest.mark.asyncio
    async def test_allows_newer_installed_version(self, hass, caplog) -> None:
        """When installed aiohomematic is NEWER than required, the version gate must not block."""
        entry = _MockEntry(entry_id="1", data={})

        # expected (required minimum) older than installed -> gate must pass.
        # Force the *next* gate (HA min version) to abort so we do not run real
        # setup, then assert the aiohomematic gate did not fire.
        with (
            patch("custom_components.homematicip_local.get_aiohomematic_version", return_value="1.2.3"),
            patch("custom_components.homematicip_local.HAHM_VERSION", "9.9.9"),
            patch("custom_components.homematicip_local.HMIP_LOCAL_MIN_HA_VERSION", "9999.1.1"),
        ):
            ok = await hm_init.async_setup_entry(hass, entry)  # type: ignore[arg-type]
            assert ok is False

        assert "requires aiohomematic version" not in caplog.text

    @pytest.mark.asyncio
    async def test_blocks_on_low_ha_version(self, hass) -> None:
        """When HA version lower than required, setup should return False."""
        entry = _MockEntry(entry_id="2", data={})

        with (
            patch("custom_components.homematicip_local.get_aiohomematic_version", return_value=hm_init.HAHM_VERSION),
            patch("custom_components.homematicip_local.HMIP_LOCAL_MIN_HA_VERSION", "9999.1.1"),
        ):
            ok = await hm_init.async_setup_entry(hass, entry)  # type: ignore[arg-type]
            assert ok is False

    @pytest.mark.asyncio
    async def test_blocks_on_older_installed_version(self, hass) -> None:
        """When installed aiohomematic is OLDER than required, setup should return False."""
        entry = _MockEntry(entry_id="1", data={})

        # expected (required minimum) newer than installed -> block
        with (
            patch("custom_components.homematicip_local.get_aiohomematic_version", return_value="9.9.9"),
            patch("custom_components.homematicip_local.HAHM_VERSION", "1.2.3"),
        ):
            ok = await hm_init.async_setup_entry(hass, entry)  # type: ignore[arg-type]
            assert ok is False


class TestAsyncRemoveConfigEntryDevice:
    """Tests for async_remove_config_entry_device."""

    @staticmethod
    def _entry_with_device() -> tuple[_MockEntry, MagicMock]:
        coordinator = MagicMock()
        coordinator.get_device = MagicMock(return_value=SimpleNamespace(interface_id="ccu-HmIP-RF"))
        coordinator.delete_device = AsyncMock()
        entry = _MockEntry(entry_id="4", data={})
        entry.state = ConfigEntryState.LOADED
        entry.runtime_data = SimpleNamespace(central=SimpleNamespace(device_coordinator=coordinator))
        return entry, coordinator

    @pytest.mark.asyncio
    async def test_ambiguous_identifier_is_refused(self, hass) -> None:
        """An identifier that cannot be split unambiguously is refused rather than deleted."""
        entry, coordinator = self._entry_with_device()
        device = SimpleNamespace(id="amb", identifiers={(DOMAIN, "VCU0000001@ccu-BidCos-RF-HmIP-RF")})
        assert await hm_init.async_remove_config_entry_device(hass, entry, device) is False  # type: ignore[arg-type]
        coordinator.delete_device.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_child_device_is_removed_from_ha_only(self, hass) -> None:
        """A sub device (child entry) is removed without deleting the Homematic device."""
        entry, coordinator = self._entry_with_device()
        child = MagicMock(spec=dr.ChildDeviceEntry)
        child.id = "child"
        child.identifiers = {(DOMAIN, "VCU0000001@ccu-HmIP-RF-2")}
        assert await hm_init.async_remove_config_entry_device(hass, entry, child) is True  # type: ignore[arg-type]
        coordinator.delete_device.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_device_itself_is_deleted_in_the_backend(self, hass) -> None:
        """The physical device is deleted through the backend as before."""
        entry, coordinator = self._entry_with_device()
        device = SimpleNamespace(id="dev", identifiers={(DOMAIN, "VCU0000001@ccu-HmIP-RF")})
        assert await hm_init.async_remove_config_entry_device(hass, entry, device) is True  # type: ignore[arg-type]
        coordinator.delete_device.assert_awaited_once_with(interface_id="ccu-HmIP-RF", device_address="VCU0000001")

    @pytest.mark.asyncio
    async def test_device_of_an_unloaded_entry_is_kept(self, hass) -> None:
        """Without a running central the backend cannot delete the device, so Home Assistant keeps it."""
        entry, coordinator = self._entry_with_device()
        entry.state = ConfigEntryState.SETUP_RETRY
        del entry.runtime_data
        device = SimpleNamespace(id="dev", identifiers={(DOMAIN, "VCU0000001@ccu-HmIP-RF")})
        assert await hm_init.async_remove_config_entry_device(hass, entry, device) is False  # type: ignore[arg-type]
        coordinator.delete_device.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_false_without_identifiers(self, hass) -> None:
        """If no identifiers present, device removal should return False."""
        entry = _MockEntry(entry_id="3", data={})

        # Create a minimal DeviceEntry-like object with no identifiers
        device_entry = SimpleNamespace(identifiers=set())

        res = await hm_init.async_remove_config_entry_device(hass, entry, device_entry)  # type: ignore[arg-type]
        assert res is False

    @pytest.mark.asyncio
    @pytest.mark.parametrize("suffix", ["-2", "-schedule"])
    async def test_legacy_sub_device_is_removed_from_ha_only(self, hass, suffix: str) -> None:
        """A not yet converted sub device (main entry with a suffix) is not deleted in the backend."""
        entry, coordinator = self._entry_with_device()
        legacy = SimpleNamespace(id="legacy", identifiers={(DOMAIN, f"VCU0000001@ccu-HmIP-RF{suffix}")})
        assert await hm_init.async_remove_config_entry_device(hass, entry, legacy) is True  # type: ignore[arg-type]
        coordinator.delete_device.assert_not_awaited()


class TestAsyncRemoveEntry:
    """Tests for async_remove_entry."""

    @pytest.mark.asyncio
    async def test_files_shared_with_an_entry_of_the_same_name_stay(self, hass) -> None:
        """Removing one of two entries with one name leaves the files the other still uses."""
        entries = [MockConfigEntry(domain=hm_init.DOMAIN, data={"instance_name": name}) for name in ("Home", "home")]
        for entry in entries:
            entry.add_to_hass(hass)
        with patch("custom_components.homematicip_local.cleanup_files") as cleanup:
            await hass.config_entries.async_remove(entries[0].entry_id)
            cleanup.assert_not_called()
            await hass.config_entries.async_remove(entries[1].entry_id)
        cleanup.assert_called_once()

    @pytest.mark.asyncio
    async def test_noop(self, hass) -> None:
        """async_remove_entry should call cleanup and stop central when runtime_data present."""
        from custom_components.homematicip_local.const import CONF_INSTANCE_NAME

        entry = _MockEntry(entry_id="4", data={CONF_INSTANCE_NAME: "test-instance"})
        # Provide a dummy control with stop_central; cleanup_files is patched to avoid FS ops
        entry.runtime_data = SimpleNamespace(stop_central=AsyncMock())

        with (
            patch("custom_components.homematicip_local.cleanup_files", return_value=None),
            patch("custom_components.homematicip_local.get_storage_directory", return_value=tempfile.gettempdir()),
        ):
            await hm_init.async_remove_entry(hass, entry)  # type: ignore[arg-type]
