"""Switch platform for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, override

from aiohomematic.central.events import DataPointStateChangedEvent, DeviceRemovedEvent, SubscriptionGroup
from aiohomematic.const import CCUType, DataPointCategory, DataPointType
from aiohomematic.exceptions import BaseHomematicException
from aiohomematic.model.hub import HmUpdate
from aiohomematic.model.update import DpUpdate
from homeassistant.components.update import UpdateDeviceClass, UpdateEntity, UpdateEntityFeature
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HomematicConfigEntry
from .const import DOMAIN
from .control_unit import ControlUnit, signal_new_data_point
from .entity_adds import async_create_entities, async_track_entity_adds
from .support import LOOM_ADMIN_ROLE_HINT, loom_forbidden_error

if TYPE_CHECKING:
    from homeassistant.helpers.typing import Undefined

_LOGGER = logging.getLogger(__name__)
ATTR_FIRMWARE_UPDATE_STATE: Final = "firmware_update_state"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Homematic(IP) Local for OpenCCU update platform."""
    control_unit: ControlUnit = entry.runtime_data
    async_add_entities = async_track_entity_adds(hass=hass, entry=entry, async_add_entities=async_add_entities)

    @callback
    def async_add_update(data_points: tuple[DpUpdate, ...]) -> None:
        """Add update from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_UPDATE: Adding %i data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicUpdate(
                control_unit=control_unit,
                data_point=data_point,
            ),
        ):
            async_add_entities(entities)

    @callback
    def async_add_hub_update(data_points: tuple[HmUpdate, ...]) -> None:
        """Add hub update from Homematic(IP) Local for OpenCCU."""
        _LOGGER.debug("ASYNC_ADD_UPDATE: Adding %i hub data points", len(data_points))

        if entities := async_create_entities(
            data_points=data_points,
            create=lambda data_point: AioHomematicHubUpdate(
                control_unit=control_unit,
                data_point=data_point,
            ),
        ):
            async_add_entities(entities)

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.UPDATE),
            target=async_add_update,
        )
    )

    entry.async_on_unload(
        func=async_dispatcher_connect(
            hass=hass,
            signal=signal_new_data_point(entry_id=entry.entry_id, platform=DataPointCategory.HUB_UPDATE),
            target=async_add_hub_update,
        )
    )

    async_add_update(data_points=control_unit.get_new_data_points(data_point_type=DataPointType.UPDATE))

    async_add_hub_update(data_points=control_unit.get_new_hub_data_points(data_point_type=HmUpdate))


class AioHomematicUpdate(UpdateEntity):
    """Representation of the HomematicIP update entity."""

    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_supported_features = UpdateEntityFeature.PROGRESS | UpdateEntityFeature.INSTALL

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_registry_enabled_default = True

    _unrecorded_attributes = frozenset({ATTR_FIRMWARE_UPDATE_STATE})

    def __init__(
        self,
        control_unit: ControlUnit,
        data_point: DpUpdate,
    ) -> None:
        """Initialize the generic entity."""
        self._cu: ControlUnit = control_unit
        self._data_point: DpUpdate = data_point
        self._attr_unique_id = f"{DOMAIN}_{data_point.unique_id}"
        # suggested_area only applies at device creation — see event.py.
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, control_unit.device_identifier(device=data_point.device))},
            suggested_area=data_point.device.room,
        )
        self._subscription_group: Final[SubscriptionGroup] = control_unit.central.event_bus.create_subscription_group(
            name=f"update_{data_point.unique_id}"
        )
        _LOGGER.debug("init: Setting up %s", data_point.full_name)

    @property
    @override
    def available(self) -> bool:
        """Return if data point is available."""
        return self._data_point.available

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the device's current firmware update state."""
        return {ATTR_FIRMWARE_UPDATE_STATE: self._data_point.device.firmware_update_state}

    @property
    @override
    def in_progress(self) -> bool | None:
        """Update installation progress."""
        return self._data_point.in_progress

    @property
    @override
    def installed_version(self) -> str | None:
        """Version installed and in use."""
        return self._data_point.firmware

    @property
    @override
    def latest_version(self) -> str | None:
        """Latest version available for install."""
        return self._data_point.latest_firmware

    @property
    @override
    def name(self) -> str | Undefined | None:
        """Return the name of the entity."""
        return self._data_point.name

    @override
    async def async_added_to_hass(self) -> None:
        """Register callbacks and load initial data."""
        self._data_point.register()
        self._subscription_group.subscribe(
            event_type=DataPointStateChangedEvent,
            event_key=self._data_point.unique_id,
            handler=self._async_entity_changed,
        )
        self._subscription_group.subscribe(
            event_type=DeviceRemovedEvent,
            event_key=self._data_point.unique_id,
            handler=self._async_device_removed,
        )

    @callback
    @override
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Take an entity_id change in place; nothing here is keyed on the entity_id."""
        super().async_entity_id_changed(old_entity_id)

    @override
    async def async_install(self, version: str | None, backup: bool, **kwargs: Any) -> None:
        """Install an update."""
        await self._data_point.update_firmware(refresh_after_update_intervals=(10, 60))

    async def async_update(self) -> None:
        """Update entity."""
        await self._data_point.refresh_firmware_data()

    @override
    async def async_will_remove_from_hass(self) -> None:
        """Run when hmip device will be removed from hass."""
        self._data_point.unregister()
        self._subscription_group.unsubscribe_all()

    @callback
    def _async_device_removed(self, *, event: DeviceRemovedEvent) -> None:
        """Handle hm device removal."""
        # Fire-and-forget: HA tracks the task internally
        _ = self.hass.async_create_task(self.async_remove(force_remove=True))

        if not self.registry_entry:
            return

        if device_id := self.registry_entry.device_id:
            # Remove from device registry.
            device_registry = dr.async_get(self.hass)
            if device_registry.async_get(device_id) is not None:
                # This will also remove associated entities from entity registry.
                device_registry.async_remove_device(device_id)

    @callback
    def _async_entity_changed(self, *, event: DataPointStateChangedEvent) -> None:
        """Handle device state changes."""
        # Don't update disabled entities
        if self.enabled:
            _LOGGER.debug("Update state changed event emitted for %s", self.name)
            self.async_schedule_update_ha_state()
        else:
            _LOGGER.debug(
                "Update state changed event for %s not emitted. Entity is disabled",
                self.name,
            )


class AioHomematicHubUpdate(UpdateEntity):
    """Representation of the HomematicIP update entity."""

    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_registry_enabled_default = True

    def __init__(
        self,
        control_unit: ControlUnit,
        data_point: HmUpdate,
    ) -> None:
        """Initialize the hub entity."""
        self._cu: ControlUnit = control_unit
        self._data_point: HmUpdate = data_point
        self._attr_unique_id = f"{DOMAIN}_{data_point.unique_id}"
        self._attr_device_info = control_unit.device_info
        # BACKUP follows has_backup rather than the type: an openccu-loom central
        # reports it from the daemon's per-central feature map, so an openccu-lite
        # box may offer it and a restricted token may not. aiohomematic's own
        # SystemInformation defines has_backup as ccu_type == OPENCCU, so the ccu
        # backend keeps exactly the feature set the type-only rule gave it.
        system_information = control_unit.central.system_information
        supported_features = UpdateEntityFeature.INSTALL
        if system_information.has_backup:
            supported_features |= UpdateEntityFeature.BACKUP
        if system_information.ccu_type == CCUType.OPENCCU:
            supported_features |= UpdateEntityFeature.PROGRESS
        self._attr_supported_features = supported_features
        self._subscription_group: Final[SubscriptionGroup] = control_unit.central.event_bus.create_subscription_group(
            name=f"hub_update_{data_point.unique_id}"
        )
        _LOGGER.debug("init: Setting up %s", data_point.full_name)

    @property
    @override
    def available(self) -> bool:
        """Return if data point is available."""
        return self._data_point.available

    @property
    @override
    def in_progress(self) -> bool | None:
        """Update installation progress."""
        return self._data_point.in_progress

    @property
    @override
    def installed_version(self) -> str | None:
        """Version installed and in use."""
        return self._data_point.current_firmware

    @property
    @override
    def latest_version(self) -> str | None:
        """Latest version available for install."""
        return self._data_point.available_firmware or self._data_point.current_firmware

    @property
    @override
    def name(self) -> str | Undefined | None:
        """Return the name of the entity."""
        return self._data_point.name

    @override
    async def async_added_to_hass(self) -> None:
        """Register callbacks and load initial data."""
        self._data_point.register()
        self._subscription_group.subscribe(
            event_type=DataPointStateChangedEvent,
            event_key=self._data_point.unique_id,
            handler=self._async_entity_changed,
        )
        self._subscription_group.subscribe(
            event_type=DeviceRemovedEvent,
            event_key=self._data_point.unique_id,
            handler=self._async_device_removed,
        )

    @callback
    @override
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Take an entity_id change in place; nothing here is keyed on the entity_id."""
        super().async_entity_id_changed(old_entity_id)

    @override
    async def async_install(self, version: str | None, backup: bool, **kwargs: Any) -> None:
        """Install an update."""
        if backup:
            await self._async_create_backup()
        try:
            await self._data_point.install()
        except loom_forbidden_error() as err:
            raise HomeAssistantError(f"install update: {LOOM_ADMIN_ROLE_HINT}") from err
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(f"Failed to install update: {bhexc}") from bhexc

    async def async_update(self) -> None:
        """Update entity."""

    @override
    async def async_will_remove_from_hass(self) -> None:
        """Run when hmip device will be removed from hass."""
        self._data_point.unregister()
        self._subscription_group.unsubscribe_all()

    async def _async_create_backup(self) -> None:
        """Create a backup before installing the update."""
        try:
            backup_data = await self._cu.central.create_backup_and_download()
            if backup_data is None:
                raise HomeAssistantError("Failed to create backup before update")

            # Save backup to file
            backup_dir = Path(self._cu.backup_directory)
            backup_path = backup_dir / backup_data.filename

            def _write_backup() -> None:
                backup_dir.mkdir(parents=True, exist_ok=True)
                backup_path.write_bytes(backup_data.content)

            await self.hass.async_add_executor_job(_write_backup)

            _LOGGER.info(
                "CCU backup saved to %s (%d bytes) before firmware update", backup_path, len(backup_data.content)
            )
        except BaseHomematicException as err:
            raise HomeAssistantError(f"Failed to create backup before update: {err}") from err

    @callback
    def _async_device_removed(self, *, event: DeviceRemovedEvent) -> None:
        """Handle hm device removal."""
        # Fire-and-forget: HA tracks the task internally
        _ = self.hass.async_create_task(self.async_remove(force_remove=True))

        if not self.registry_entry:
            return

        if device_id := self.registry_entry.device_id:
            # Remove from device registry.
            device_registry = dr.async_get(self.hass)
            if device_registry.async_get(device_id) is not None:
                # This will also remove associated entities from entity registry.
                device_registry.async_remove_device(device_id)

    @callback
    def _async_entity_changed(self, *, event: DataPointStateChangedEvent) -> None:
        """Handle device state changes."""
        # Don't update disabled entities
        if self.enabled:
            _LOGGER.debug("Update state changed event emitted for %s", self.name)
            self.async_schedule_update_ha_state()
        else:
            _LOGGER.debug(
                "Update state changed event for %s not emitted. Entity is disabled",
                self.name,
            )
