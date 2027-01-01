"""Homematic(IP) Local for OpenCCU is a Python 3 module for Home Assistant and Homematic(IP) devices."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
import contextlib
from dataclasses import dataclass
import logging
import re
import socket
import time
from typing import Any, Final, TypeAlias, cast

from awesomeversion import AwesomeVersion

from aiohomematic import __version__ as HAHM_VERSION
from aiohomematic.const import (
    DEFAULT_ENABLE_SYSVAR_SCAN,
    DEFAULT_UN_IGNORES,
    DUMMY_SERIAL,
    IDENTIFIER_SEPARATOR,
    CentralState,
    IntegrationIssueType,
    Interface,
    OptionalSettings,
    is_interface_default_port,
)
from aiohomematic.exceptions import AuthFailure, BaseHomematicException
from aiohomematic.store.persistent import cleanup_files
from aiohomematic.support import find_free_port, get_ip_addr
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import CONF_HOST, CONF_PORT, EVENT_HOMEASSISTANT_STOP, __version__ as HA_VERSION_STR
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryError, ConfigEntryNotReady, HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er, issue_registry as ir
from homeassistant.helpers.entity_registry import async_migrate_entries
from homeassistant.helpers.storage import Store
from homeassistant.util.hass_dict import HassKey

from .backup import async_follow_backup_support
from .const import (
    ACTION_NUMBER_STORAGE_KEY_PREFIX,
    ACTION_SELECT_STORAGE_KEY_PREFIX,
    BACKEND_LOOM,
    CCU_CREDENTIAL_KEYS,
    CONF_ACTION_SELECT_VALUES,
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_CALLBACK_PORT_XML_RPC,
    CONF_COMMAND_THROTTLE_INTERVAL,
    CONF_CUSTOM_PORTS,
    CONF_DISABLE_CONFIG_PANEL,
    CONF_ENABLE_PROGRAM_SCAN,
    CONF_ENABLE_SYSTEM_NOTIFICATIONS,
    CONF_ENABLE_SYSVAR_SCAN,
    CONF_INSTANCE_NAME,
    CONF_INTERFACE,
    CONF_LOOM_BOX_TOKEN,
    CONF_LOOM_TOKEN,
    CONF_OPTIONAL_SETTINGS,
    CONF_SYS_SCAN_INTERVAL,
    CONF_TLS,
    CONF_UN_IGNORES,
    CONF_VERIFY_TLS,
    DEFAULT_AUTO_CONFIRM_NEW_DEVICES_TIMEOUT,
    DEFAULT_COMMAND_THROTTLE_INTERVAL,
    DEFAULT_DISABLE_CONFIG_PANEL,
    DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS,
    DEFAULT_SYS_SCAN_INTERVAL,
    DOMAIN,
    ENTRY_MINOR_VERSION,
    ENTRY_VERSION,
    HMIP_LOCAL_MIN_HA_VERSION,
    HMIP_LOCAL_PLATFORMS,
    ISSUE_TYPE_CALLBACK,
    ISSUE_TYPE_CONNECTION,
    LEGACY_LOOM_BOX_KEYS,
    LOOM_CREDENTIAL_KEYS,
)
from .control_unit import ControlConfig, ControlUnit, get_storage_directory
from .device_icon import ICON_VIEW_REGISTERED_KEY, DeviceIconView
from .entity_adds import async_cancel_entity_adds, async_create_entity_adds
from .firmware_notice import async_follow_new_firmware
from .loom_editor import async_register_loom_editor_view, async_resume_loom_editor
from .loom_serial import async_follow_loom_serial, loom_central_issue_id
from .mqtt import async_update_mqtt_prefix_issues
from .panel import async_register_cards, async_register_panel, async_unregister_cards, async_unregister_panel
from .services import async_get_loaded_config_entries, async_setup_services, async_unload_services
from .support import (
    LOOM_ADMIN_ROLE_HINT,
    async_delete_issues,
    cleanup_instance_name,
    get_aiohomematic_version,
    get_device_address_from_identifiers,
    get_device_identifier,
    is_instance_name_used,
    loom_forbidden_error,
    realign_hub_unique_id,
)
from .websocket_api import async_discard_sessions, async_register_websocket_commands

HA_VERSION = AwesomeVersion(HA_VERSION_STR)
HomematicConfigEntry: TypeAlias = ConfigEntry[ControlUnit]


@dataclass(kw_only=True, slots=True)
class HomematicData:
    """Common data for shared Homematic ip local data."""

    default_callback_port_xml_rpc: int | None = None


HM_KEY: HassKey[HomematicData] = HassKey(DOMAIN)
# Nothing is sent to it: connecting a datagram socket only looks up the route.
_ROUTE_CHECK_PORT: Final = 80
_LOGGER = logging.getLogger(__name__)

# Issue types that a setup of the config entry has to withdraw itself, because
# nothing else ever will: what would take them back is a per-session object
# that is rebuilt empty together with the entry. A connection issue is only
# withdrawn for an interface the central's connection state tracker holds
# (``CentralConnectionState.remove_issue``), and a restored callback only for a
# client whose ``_is_callback_alive`` had been set to False — both start out
# blank, so a repair left over from the previous session would stay forever. A
# fault that is still present raises its issue anew within seconds of the
# start. ``client`` is deliberately not in this list: a fresh client always
# transitions to CONNECTED, and that transition withdraws the repair.
_STALE_ISSUE_TYPES: tuple[str, ...] = (
    IntegrationIssueType.PING_PONG_MISMATCH,
    IntegrationIssueType.FETCH_DATA_FAILED,
    IntegrationIssueType.INCOMPLETE_DEVICE_DATA,
    ISSUE_TYPE_CALLBACK,
    ISSUE_TYPE_CONNECTION,
)


def _cleanup_stale_issues(*, hass: HomeAssistant, entry_id: str) -> None:
    """Delete stale issues from previous sessions for this config entry."""
    for issue_id in async_delete_issues(hass=hass, entry_id=entry_id, issue_types=_STALE_ISSUE_TYPES):
        _LOGGER.debug("Deleted stale issue %s on startup", issue_id)


def _any_entry_has_panel_enabled(*, hass: HomeAssistant) -> bool:
    """
    Return True if any loaded config entry has the config panel enabled.

    Entries on both backends count. On a CCU entry the panel is the
    integration's own editor; on an openccu-loom entry it hosts the daemon's
    device editor component, relayed through this integration (``loom_editor``;
    the panel side is SukramJ/homematicip-local-frontend#128). A daemon
    without the component answers the editor manifest with ``available:
    false``, and the panel keeps that entry's editor off.

    The panel is registered once for all entries, so one enabled entry is
    enough.
    """
    for entry in hass.config_entries.async_entries(domain=DOMAIN, include_ignore=False, include_disabled=False):
        if entry.data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_DISABLE_CONFIG_PANEL, DEFAULT_DISABLE_CONFIG_PANEL):
            continue
        # An entry registers the panel at the end of its own setup.
        if entry.state in (ConfigEntryState.LOADED, ConfigEntryState.SETUP_IN_PROGRESS):
            return True
    return False


class _NeverRaised(Exception):
    """Placeholder type so an `except` clause can be written unconditionally."""


def _loom_incompatible_version_error() -> type[Exception]:
    """
    Return the loom client's incompatible-version error, or an unraisable stand-in.

    Imported lazily like every other `openccu_loom_client` reference in this
    integration, and degraded to a type nothing raises when the package is
    absent — the `except` clause then simply never matches, which is the
    correct behaviour on a backend that has no daemon.
    """
    try:
        from openccu_loom_client import LoomIncompatibleVersionError  # noqa: PLC0415
    except ImportError:
        return _NeverRaised
    return cast("type[Exception]", LoomIncompatibleVersionError)


async def _async_check_ccu_route(*, entry: HomematicConfigEntry) -> None:
    """
    Raise ConfigEntryNotReady while there is no way to the CCU's address.

    A central determines the address the CCU calls back once, at its start.
    Without a name server or a route, as after a power cut, that start fails or
    settles on an address the CCU cannot reach. Checked before the central
    exists, because stopping one that never connected empties its cache files.
    """
    host = entry.data[CONF_HOST]
    try:
        addresses = await asyncio.get_running_loop().getaddrinfo(host, _ROUTE_CHECK_PORT, type=socket.SOCK_DGRAM)
        # The central looks for an IPv4 address only and does without one for any other CCU.
        if any(family == socket.AF_INET for family, *_ in addresses):
            await get_ip_addr(host=host, port=_ROUTE_CHECK_PORT)
    except (BaseHomematicException, OSError) as err:
        raise ConfigEntryNotReady(f"No route to the CCU at {host}: {err}") from err


async def _async_undo_forwarded_setup(
    *, hass: HomeAssistant, entry: HomematicConfigEntry, control: ControlUnit
) -> None:
    """
    Unload the forwarded platforms and stop the central of a setup that fails after forwarding.

    Home Assistant leaves forwarded platforms in place when `async_setup_entry`
    raises and refuses to set them up again on the next attempt ("has already
    been setup"), so the reload after reauthentication or the retry would load
    an entry without entities.
    """
    await async_cancel_entity_adds(hass=hass, entry=entry)
    await hass.config_entries.async_unload_platforms(entry, HMIP_LOCAL_PLATFORMS)
    await control.stop_central()


async def async_setup_entry(hass: HomeAssistant, entry: HomematicConfigEntry) -> bool:
    """Set up Homematic(IP) Local for OpenCCU from a config entry."""
    # The openccu-loom backend talks to the daemon via openccu-loom-client
    # and does not depend on the aiohomematic runtime version, so skip the
    # aiohomematic version gate for it.
    is_loom_backend = entry.data.get(CONF_BACKEND) == BACKEND_LOOM
    if (
        is_loom_backend
        and not entry.data.get(CONF_LOOM_BOX_TOKEN)
        and any(entry.data.get(key) for key in LEGACY_LOOM_BOX_KEYS)
    ):
        # An earlier release reached the openccu-lite box with a box web
        # account; the client now needs a box API token instead. Without one
        # the entry would silently connect to the box host directly, so it is
        # sent through reauthentication, which pairs with the box.
        raise ConfigEntryAuthFailed("The openccu-lite box connection needs pairing with the box")
    expected_version = await get_aiohomematic_version(hass=hass, domain=entry.domain, package_name="aiohomematic")
    # Only block when the installed aiohomematic is OLDER than the version this
    # release was built against. A newer (patch) version is fine and must not
    # abort setup - HA/pip can legitimately resolve a newer aiohomematic than
    # the manifest pin via transitive, upper-bound-less dependencies.
    if (
        not is_loom_backend
        and expected_version is not None
        and AwesomeVersion(HAHM_VERSION) < AwesomeVersion(expected_version)
    ):
        _LOGGER.error(
            "This release of Homematic(IP) Local for OpenCCU requires aiohomematic version %s or newer, "
            "but found the older version %s. "
            "Looks like HA has a problem with dependency management. "
            "This is NOT an issue of the integration.",
            expected_version,
            HAHM_VERSION,
        )
        _LOGGER.warning("Homematic(IP) Local for OpenCCU setup blocked")
        return False
    _LOGGER.debug(
        "Homematic(IP) Local for OpenCCU setup with aiohomematic version %s",
        HAHM_VERSION,
    )

    if AwesomeVersion(HMIP_LOCAL_MIN_HA_VERSION) > HA_VERSION:
        _LOGGER.warning(
            "This release of Homematic(IP) Local for OpenCCU requires HA version %s and above",
            HMIP_LOCAL_MIN_HA_VERSION,
        )
        _LOGGER.warning("Homematic(IP) Local for OpenCCU setup blocked")
        return False

    # Clean up stale issues from previous sessions
    _cleanup_stale_issues(hass=hass, entry_id=entry.entry_id)

    # For the openccu-loom backend, migrate any legacy aiohomematic entity
    # unique_ids to the canonical loom/serial scheme before entities are
    # (re)created, so existing entities keep their identity on cutover.
    central_id = (entry.unique_id or entry.entry_id)[-10:].lower()
    if is_loom_backend:
        await _async_migrate_loom_unique_ids(hass, entry)
    else:
        # Switched back from loom: strip the loom_ namespace. Then align any
        # legacy entry_id-anchored hub keys onto the CCU-serial scheme.
        await _async_restore_aiohomematic_unique_ids(hass, entry)
        await _async_migrate_aiohomematic_hub_unique_ids(hass, entry)
    # Both backends inherited CUxD keys without the central-id slot; scope them
    # once. Runs after the scheme migrations above so it sees final-shape keys.
    cuxd_namespace = "loom_" if is_loom_backend else ""
    _async_repair_cuxd_event_group_unique_ids(hass, entry, namespace=cuxd_namespace)
    await _async_migrate_cuxd_unique_ids(hass, entry, namespace=cuxd_namespace, central_id=central_id)
    # Device registry entries keyed on a backend's own interface id move onto
    # the backend-neutral one. Runs before the platforms are forwarded, so no
    # freshly keyed device exists yet and the rename is plain.
    _async_migrate_device_identifiers(hass, entry)

    if not is_loom_backend:
        await _async_check_ccu_route(entry=entry)

    hass.data.setdefault(HM_KEY, HomematicData())
    if (default_callback_port_xml_rpc := hass.data[HM_KEY].default_callback_port_xml_rpc) is None:
        default_callback_port_xml_rpc = find_free_port()
        hass.data[HM_KEY].default_callback_port_xml_rpc = default_callback_port_xml_rpc

    # Check if this is an initial setup (no devices exist for this entry)
    # If so, enable auto-confirm for new devices during a time window
    device_registry = dr.async_get(hass)
    # The central has a device from the first attempt on, also when that one failed.
    existing_devices = [
        device
        for device in dr.async_entries_for_config_entry(device_registry, entry.entry_id)
        if device.entry_type is not dr.DeviceEntryType.SERVICE
    ]
    auto_confirm_until: float | None = None
    if len(existing_devices) == 0:
        auto_confirm_until = time.monotonic() + DEFAULT_AUTO_CONFIRM_NEW_DEVICES_TIMEOUT
        _LOGGER.debug(
            "Initial setup detected for %s. Auto-confirming new devices for %s seconds",
            entry.data.get(CONF_INSTANCE_NAME),
            DEFAULT_AUTO_CONFIRM_NEW_DEVICES_TIMEOUT,
        )

    control = await ControlConfig(
        hass=hass,
        entry_id=entry.entry_id,
        data=entry.data,
        # The config entry's HA unique_id is the CCU serial; inject it so
        # the loom backend keys entities identically to the unique_id
        # registry migration above.
        serial=entry.unique_id,
        auto_confirm_until=auto_confirm_until,
        default_callback_port_xml_rpc=default_callback_port_xml_rpc,
    ).create_control_unit()
    entry.runtime_data = control
    entity_adds = async_create_entity_adds(hass=hass, entry=entry)
    await hass.config_entries.async_forward_entry_setups(entry, HMIP_LOCAL_PLATFORMS)
    entity_adds.async_platforms_ready()
    try:
        await control.start_central()
        await _async_finish_setup(hass=hass, entry=entry, control=control)
    except Exception as err:
        await _async_undo_forwarded_setup(hass=hass, entry=entry, control=control)
        if (setup_error := _setup_error(entry=entry, err=err)) is not None:
            raise setup_error from err
        raise
    return True


def _setup_error(*, entry: HomematicConfigEntry, err: Exception) -> HomeAssistantError | None:
    """Return the error that tells Home Assistant how to go on after a failed start, or None for any other failure."""
    if isinstance(err, AuthFailure):
        _LOGGER.warning(
            "Authentication failed for %s. Triggering reauthentication flow",
            entry.data.get(CONF_INSTANCE_NAME),
        )
        return ConfigEntryAuthFailed("Authentication failed")
    # Before the general error, which it subclasses.
    if isinstance(err, _loom_incompatible_version_error()):
        # Not a transient failure: the daemon on the other end speaks a
        # contract this build cannot, and retrying reaches the same daemon
        # with the same answer until somebody upgrades one side. Raising
        # ConfigEntryError stops the retry loop and tells the user, where
        # ConfigEntryNotReady would retry forever behind a spinner.
        _LOGGER.error(
            "The openccu-loom daemon for %s is not compatible with this integration: %s",
            entry.data.get(CONF_INSTANCE_NAME),
            err,
        )
        return ConfigEntryError(str(err))
    if isinstance(err, BaseHomematicException | OSError):
        # The daemon did not answer or is not ready yet, the callback port is
        # taken, the network is down. Home Assistant retries with backoff.
        backend = "openccu-loom daemon" if entry.data.get(CONF_BACKEND) == BACKEND_LOOM else "CCU"
        return ConfigEntryNotReady(f"No connection to the {backend}: {err}")
    return None


async def _async_finish_setup(*, hass: HomeAssistant, entry: HomematicConfigEntry, control: ControlUnit) -> None:
    """Register what the integration offers beside its platforms, once the central runs."""
    is_loom_backend = entry.data.get(CONF_BACKEND) == BACKEND_LOOM
    if not is_loom_backend:
        await _async_reanchor_hub_unique_ids_on_serial_change(hass, entry, control)
    await async_setup_services(hass)

    # Register WebSocket commands once (HA raises on duplicate registration)
    if not hass.data.get("homematicip_local_ws_registered"):
        async_register_websocket_commands(hass)
        hass.data["homematicip_local_ws_registered"] = True

    # Register device icon proxy view once
    if not hass.data.get(ICON_VIEW_REGISTERED_KEY):
        hass.http.register_view(DeviceIconView)
        hass.data[ICON_VIEW_REGISTERED_KEY] = True

    # Register the openccu-loom editor module view once
    if is_loom_backend:
        async_register_loom_editor_view(hass=hass)
        async_resume_loom_editor(hass=hass, entry=entry)

    # Register or unregister the panel per config-entry settings and
    # backend — see _any_entry_has_panel_enabled for what counts.
    if _any_entry_has_panel_enabled(hass=hass):
        await async_register_panel(hass)
    else:
        async_unregister_panel(hass)

    async_update_mqtt_prefix_issues(hass=hass)

    # Register Lovelace cards (always, independent of panel setting)
    await async_register_cards(hass)

    # Register on HA stop event to gracefully shutdown Homematic(IP) Local connection
    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, control.stop_central))
    entry.async_on_unload(entry.add_update_listener(update_listener))
    # After the update listener: it reloads the entry when the check takes over a new serial.
    async_follow_loom_serial(hass=hass, entry=entry)
    async_follow_new_firmware(hass=hass, entry=entry)
    async_follow_backup_support(hass=hass, entry=entry)


async def async_unload_entry(hass: HomeAssistant, entry: HomematicConfigEntry) -> bool:
    """Unload a config entry."""
    await async_unload_services(hass)
    # An entity added after the platforms are unloaded would never be removed
    await async_cancel_entity_adds(hass=hass, entry=entry)
    # Then unload platforms so entities can unsubscribe from events
    # (async_will_remove_from_hass is called for each entity)
    unload_ok = await hass.config_entries.async_unload_platforms(entry, HMIP_LOCAL_PLATFORMS)
    # Finally stop the central unit
    if hasattr(entry, "runtime_data") and (control := entry.runtime_data):
        await control.stop_central()
    async_discard_sessions(hass=hass, entry_id=entry.entry_id)
    if len(async_get_loaded_config_entries(hass=hass)) == 0:
        async_unregister_panel(hass)
        async_unregister_cards(hass)
        # Two entries can be unloaded at the same time.
        hass.data.pop(HM_KEY, None)
    elif not _any_entry_has_panel_enabled(hass=hass):
        async_unregister_panel(hass)
    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: HomematicConfigEntry) -> None:
    """Handle removal of an entry."""
    ir.async_delete_issue(hass=hass, domain=DOMAIN, issue_id=loom_central_issue_id(entry_id=entry.entry_id))
    async_update_mqtt_prefix_issues(hass=hass)
    for prefix in (ACTION_NUMBER_STORAGE_KEY_PREFIX, ACTION_SELECT_STORAGE_KEY_PREFIX):
        await Store(hass, 1, f"{prefix}.{entry.entry_id}").async_remove()
    instance_name = entry.data[CONF_INSTANCE_NAME]
    if is_instance_name_used(hass=hass, instance_name=instance_name, entry_id=entry.entry_id):
        _LOGGER.debug("Keeping the cache files of %s, another entry uses the same name", instance_name)
        return
    # The files carry the name of the central, which is the cleaned one.
    cleanup_files(
        central_name=cleanup_instance_name(instance_name=instance_name),
        storage_directory=get_storage_directory(hass=hass),
    )


async def async_remove_config_entry_device(
    hass: HomeAssistant, entry: HomematicConfigEntry, device_entry: dr.DeviceEntry | dr.ChildDeviceEntry
) -> bool:
    """
    Remove a config entry from a device.

    A sub device (a channel group or the schedule) is a grouping in Home
    Assistant only; the backend has nothing to delete for it. Home Assistant
    hands the hook the child entry itself and removes just that child when the
    hook returns True, so the device and its other sub devices stay. Calling
    delete_device for it removed the whole Homematic device with all its
    entities, and on the openccu-loom backend unpaired it from the CCU.
    """
    if isinstance(device_entry, dr.ChildDeviceEntry):
        _LOGGER.debug("Removing sub device %s from Home Assistant only", device_entry.id)
        return True

    # A legacy sub device not yet converted to a child is a main entry whose
    # identifier ends in -<group_no> or -schedule. Treat it the same way; when
    # the identifier cannot be split unambiguously, refuse rather than risk
    # deleting (or unpairing) the whole device.
    match _sub_device_suffix(identifiers=device_entry.identifiers):
        case None:
            _LOGGER.warning(
                "Device %s not removed: its identifier does not say whether it is a sub device", device_entry.id
            )
            return False
        case "":
            pass
        case _:
            _LOGGER.debug("Removing legacy sub device %s from Home Assistant only", device_entry.id)
            return True

    if (device_address := get_device_address_from_identifiers(identifiers=device_entry.identifiers)) is None:
        return False

    # The interface id is read off the device rather than parsed out of the
    # identifier: the identifier is backend-neutral now, while delete_device
    # needs the id the running backend routes on.
    if entry.state is not ConfigEntryState.LOADED:
        _LOGGER.warning("Device %s not removed: the entry is not connected to its CCU", device_entry.id)
        return False
    if (control_unit := entry.runtime_data) and (
        hm_device := control_unit.central.device_coordinator.get_device(address=device_address)
    ):
        try:
            await control_unit.central.device_coordinator.delete_device(
                interface_id=hm_device.interface_id, device_address=device_address
            )
        except loom_forbidden_error():
            _LOGGER.warning("delete_device %s refused: %s", device_address, LOOM_ADMIN_ROLE_HINT)
            return False
        except BaseHomematicException as bhexc:
            _LOGGER.warning("delete_device %s failed: %s", device_address, bhexc)
            return False
        _LOGGER.debug(
            "Called delete_device: %s, %s",
            hm_device.interface_id,
            device_address,
        )
    return True


async def update_listener(hass: HomeAssistant, entry: HomematicConfigEntry) -> None:
    """Handle options update."""
    await hass.config_entries.async_reload(entry.entry_id)


def _sub_device_suffix(*, identifiers: set[tuple[str, str]]) -> str | None:
    """
    Return the sub-device suffix of a device's own identifier.

    ``""`` for a device itself or one without an identifier of this
    integration, ``-<group_no>`` or ``-schedule`` for a sub device, ``None``
    when the identifier cannot be split unambiguously (see
    ``_split_device_identifier``).
    """
    for domain, identifier in identifiers:
        if domain == DOMAIN and IDENTIFIER_SEPARATOR in identifier:
            if (parts := _split_device_identifier(identifier)) is None:
                return None
            return parts[2]
    return ""


def _split_device_identifier(identifier: str) -> tuple[str, str, str] | None:
    """
    Split a device identifier into address, interface and sub-device suffix.

    ``<address>@<central>-<interface>[-<group_no>|-schedule]`` is parsed
    against the ``Interface`` values rather than with a suffix pattern: the
    leading component is a CCU or instance name that may contain anything,
    including a dash and a digit, so only the interface itself is a reliable
    landmark, and of one that occurs twice the last. ``None`` when the
    identifier carries no separator, no known interface, or more than one —
    the last of which would make the split ambiguous (a CCU named after an
    interface), and is better skipped than guessed.
    """
    address, separator, remainder = identifier.partition(IDENTIFIER_SEPARATOR)
    if not separator:
        return None
    matches = [interface for interface in Interface if f"-{interface}" in remainder]
    if len(matches) != 1:
        return None
    interface = matches[0]
    _, _, suffix = remainder.rpartition(f"-{interface}")
    if suffix and not suffix.startswith("-"):
        # The interface matched inside a longer word rather than as its own
        # trailing component (``…-HmIP-RFX``); not ours to rewrite.
        return None
    return address, str(interface), suffix


def _neutral_device_identifier(identifier: str, *, instance_name: str) -> str:
    """Return the backend-neutral form of a device identifier, or the identifier itself when it has none."""
    if (parts := _split_device_identifier(identifier)) is None:
        return identifier
    address, interface, suffix = parts
    # Composed by the same function as the identifiers of the platforms.
    neutral = get_device_identifier(instance_name=instance_name, address=address, interface=interface)
    return identifier if neutral is None else f"{neutral}{suffix}"


@callback
def _async_move_child_devices(
    hass: HomeAssistant,
    entry: HomematicConfigEntry,
    *,
    old_parent_id: str,
    new_parent_id: str,
    instance_name: str,
) -> int:
    """
    Re-create the child devices of a parent about to be removed under the parent that survives.

    HA does not reparent a child device, and removing a parent removes its
    children with every entity of this config entry on them. So each child is
    registered anew under the survivor — on the backend-neutral identifier,
    which lets a child the survivor already holds take it over — its entities
    are moved, and its area and custom name follow when the target has none.
    The old child then goes down with its parent. Returns the number of
    children handed over.
    """
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    moved = 0
    for child in dr.async_entries_for_parent_device(device_registry, old_parent_id):
        identifiers = {
            (
                domain,
                _neutral_device_identifier(identifier, instance_name=instance_name) if domain == DOMAIN else identifier,
            )
            for domain, identifier in child.identifiers
        }
        # A child of the survivor can still wait for its own rename.
        target = next(
            (
                candidate
                for candidate in dr.async_entries_for_parent_device(device_registry, new_parent_id)
                if any(
                    (domain, _neutral_device_identifier(identifier, instance_name=instance_name)) in identifiers
                    for domain, identifier in candidate.identifiers
                )
            ),
            None,
        )
        if target is None:
            if identifiers == child.identifiers:
                # The child is on the key already and is removed with its parent: give the key away first.
                device_registry.async_update_child_device(child.id, new_identifiers={(DOMAIN, f"moved_{child.id}")})
            target = device_registry.async_get_or_create_child(
                config_entry_id=entry.entry_id,
                identifiers=identifiers,
                name=child.name,
                parent_device_id=new_parent_id,
            )
        device_registry.async_update_child_device(
            target.id,
            area_id=target.area_id if target.area_id is not None else child.area_id,
            name_by_user=target.name_by_user if target.name_by_user is not None else child.name_by_user,
        )
        for entity_entry in er.async_entries_for_device(entity_registry, child.id, include_disabled_entities=True):
            entity_registry.async_update_entity(entity_entry.entity_id, device_id=target.id)
        _LOGGER.info("Moved child device %s under the surviving parent %s", sorted(identifiers), new_parent_id)
        moved += 1
    return moved


@callback
def _async_migrate_child_device_identifiers(
    hass: HomeAssistant, entry: HomematicConfigEntry, *, instance_name: str
) -> tuple[int, int]:
    """
    Move child device entries onto the backend-neutral identifier.

    The child counterpart of the main-device pass: a plain rename when the
    target key is free, otherwise the entities move onto the child already
    holding it and the stale child is removed. Returns (migrated, merged).
    """
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    migrated = merged = 0
    for child in list(dr.async_child_entries_for_config_entry(device_registry, entry.entry_id)):
        for domain, identifier in child.identifiers:
            if domain != DOMAIN:
                continue
            if (new_identifier := _neutral_device_identifier(identifier, instance_name=instance_name)) == identifier:
                continue
            if (
                existing_child := device_registry.async_get_child_device_by_identifier(
                    (DOMAIN, new_identifier), entry.entry_id
                )
            ) is not None and existing_child.id != child.id:
                _LOGGER.info(
                    "Merging child device %s into the entry already holding %s, so its device_id survives",
                    identifier,
                    new_identifier,
                )
                for entity_entry in er.async_entries_for_device(
                    entity_registry, child.id, include_disabled_entities=True
                ):
                    entity_registry.async_update_entity(entity_entry.entity_id, device_id=existing_child.id)
                device_registry.async_remove_device(child.id)
                merged += 1
                break
            _LOGGER.info("Migrating child device identifier: %s -> %s", identifier, new_identifier)
            device_registry.async_update_child_device(child.id, new_identifiers={(DOMAIN, new_identifier)})
            migrated += 1
            break
    return migrated, merged


@callback
def _async_migrate_device_identifiers(hass: HomeAssistant, entry: HomematicConfigEntry) -> None:
    """
    Move device registry entries onto the backend-neutral identifier.

    Both backends compose ``<address>@<central>-<interface>``, but disagree on
    the leading component: aiohomematic uses the HA instance name, openccu-loom
    the daemon's own CCU name. A backend switch therefore used to leave every
    device entry behind and create a second one beside it — the entities moved
    on (their unique_ids are migrated), the ``device_id`` did not, and with it
    went the area, the custom name and every automation pointing at the device.

    This rewrites those entries onto the neutral key. On the direct-CCU backend
    the neutral key is what aiohomematic already produced, so nothing matches
    and the pass is a no-op.

    Runs before ``async_forward_entry_setups``, where no freshly keyed entry
    exists yet. Two outcomes per entry:

    - the target key is free: a plain rename, the ``device_id`` survives.
    - the target key is taken, which is what a registry looks like after a
      switch that already happened: the entry created first survives, because
      its ``device_id`` is the one automations use. The entities and children
      of the other one are moved over, its area and custom name as well where
      the survivor has none, and it is removed.

    Child devices (channel groups, schedules) get the same two outcomes. One
    difference: HA cannot reparent a child, and removing a parent removes its
    children together with their entities — so the children of a merged-away
    parent are re-created under the survivor and hand their entities over
    first.

    Idempotent: an entry already on the neutral key is skipped, so a second
    start migrates nothing.
    """
    instance_name = entry.data[CONF_INSTANCE_NAME]
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    migrated = merged = 0

    for device_entry in list(dr.async_entries_for_config_entry(device_registry, entry.entry_id)):
        if device_registry.async_get(device_entry.id) is None:
            continue  # merged into another entry meanwhile
        for domain, identifier in device_entry.identifiers:
            if domain != DOMAIN:
                continue
            if (new_identifier := _neutral_device_identifier(identifier, instance_name=instance_name)) == identifier:
                continue
            if (
                existing := device_registry.async_get_device_by_identifier((DOMAIN, new_identifier), entry.entry_id)
            ) is not None:
                if existing.id == device_entry.id:
                    continue
                survivor, stale = existing, device_entry
                if device_entry.created_at < existing.created_at:
                    survivor, stale = device_entry, existing
                _LOGGER.info("Merging the device entries of %s, so the older device_id survives", new_identifier)
                for entity_entry in er.async_entries_for_device(
                    entity_registry, stale.id, include_disabled_entities=True
                ):
                    entity_registry.async_update_entity(entity_entry.entity_id, device_id=survivor.id)
                for via_linked in dr.async_entries_for_config_entry(device_registry, entry.entry_id):
                    if via_linked.via_device_id == stale.id:
                        device_registry.async_update_device(via_linked.id, via_device_id=survivor.id)
                merged += _async_move_child_devices(
                    hass,
                    entry,
                    old_parent_id=stale.id,
                    new_parent_id=survivor.id,
                    instance_name=instance_name,
                )
                device_registry.async_remove_device(stale.id)
                device_registry.async_update_device(
                    survivor.id,
                    new_identifiers={(DOMAIN, new_identifier)},
                    area_id=survivor.area_id if survivor.area_id is not None else stale.area_id,
                    name_by_user=survivor.name_by_user if survivor.name_by_user is not None else stale.name_by_user,
                )
                merged += 1
                break
            _LOGGER.info("Migrating device identifier: %s -> %s", identifier, new_identifier)
            device_registry.async_update_device(device_entry.id, new_identifiers={(DOMAIN, new_identifier)})
            migrated += 1
            break

    child_migrated, child_merged = _async_migrate_child_device_identifiers(hass, entry, instance_name=instance_name)
    migrated += child_migrated
    merged += child_merged

    if migrated or merged:
        _LOGGER.info(
            "Moved %s device registry entries onto the backend-neutral identifier, merged %s",
            migrated,
            merged,
        )


async def _async_migrate_event_entity_unique_ids(hass: HomeAssistant, entry: HomematicConfigEntry) -> None:
    """Migrate event entity unique_ids from channel-based to event_group-based format."""

    @callback
    def update_event_entity_unique_id(entity_entry: er.RegistryEntry) -> dict[str, str] | None:
        """Update unique ID of event entity entry."""
        # Only migrate event platform entities
        if entity_entry.domain != "event":
            return None
        # Check if this is an old-format unique_id (doesn't contain "event_group_")
        if "event_group_" in entity_entry.unique_id:
            return None
        # Extract the channel unique_id part after the domain prefix
        prefix = f"{DOMAIN}_"
        if not entity_entry.unique_id.startswith(prefix):
            return None
        channel_unique_id = entity_entry.unique_id[len(prefix) :]
        # Create new unique_id with event_group format (default to keypress)
        new_unique_id = f"{DOMAIN}_event_group_keypress_{channel_unique_id}"
        _LOGGER.debug(
            "Migrating event entity unique_id: %s -> %s",
            entity_entry.unique_id,
            new_unique_id,
        )
        return {"new_unique_id": new_unique_id}

    await async_migrate_entries(hass, entry.entry_id, update_event_entity_unique_id)


# aiohomematic appends ``_sensor`` to the unique_id of a data point it forces to
# the sensor category (``DataPointCategory.SENSOR``). The only forced parameter
# is ``LEVEL`` on ``HmIP-eTRV*`` / ``HmIP-HEATING`` (aiohomematic
# ``_SWITCH_DP_TO_SENSOR``); the loom backend keys it without the suffix.
_FORCED_SENSOR_SUFFIX: Final = "_sensor"
_FORCED_SENSOR_LEVEL_SUFFIX: Final = f"_level{_FORCED_SENSOR_SUFFIX}"
_FORCED_SENSOR_MODELS: Final = ("HmIP-eTRV", "HmIP-HEATING")
_EVENT_GROUP_PREFIX: Final = "event_group_"


def _loom_migrated_unique_id(unique_id: str, *, entry_suffix: str, serial_suffix: str) -> str | None:
    """Map a legacy aiohomematic HA ``unique_id`` to the loom/serial scheme.

    HA stores ``{DOMAIN}_<routing-key>``. The openccu-loom backend keys its
    data points with the canonical ``loom_<routing-key>`` (the CCU serial
    suffix fills the central-id slot of hub / internal / virtual-remote
    keys, replacing aiohomematic's ``entry_id[-10:]`` prefix). This rewrites
    the legacy key to the loom one; see openccu-loom
    ``docs/external-clients/ha-unique-id-migration.md``.

    Two aiohomematic key shapes differ from the loom routing key beyond the
    namespace and are normalised here:

    * Event groups (``event_group_<type>_<rest>``): the loom backend emits
      them as ``loom_event_group_<type>_<rest>``. A virtual-remote group
      carries the central-id slot inside ``<rest>``; it is swapped like a hub
      key.
    * Forced sensors: aiohomematic appends ``_sensor`` to a data point it
      forces to the sensor category (``LEVEL`` on ``HmIP-eTRV`` /
      ``HmIP-HEATING``); the loom backend keys it without the suffix.

    Returns ``None`` when no rewrite applies: already migrated, not one of
    our entities, or the per-central backup button, which is not a
    data-point routing key.
    """
    prefix = f"{DOMAIN}_"
    if not unique_id.startswith(prefix):
        return None
    key = unique_id[len(prefix) :]
    if key.startswith("loom_"):  # idempotent
        return None
    if key.endswith("_create_backup"):
        return None
    if key.endswith(_FORCED_SENSOR_LEVEL_SUFFIX):
        key = key.removesuffix(_FORCED_SENSOR_SUFFIX)
    if key.startswith(_EVENT_GROUP_PREFIX):
        # A virtual-remote event group carries the legacy entry_id slot right
        # after the event type; swap it for the serial like a hub key.
        legacy_slot = f"_{entry_suffix}_"
        if legacy_slot in key:
            key = key.replace(legacy_slot, f"_{serial_suffix}_", 1)
        return f"{prefix}loom_{key}"
    if key.startswith("openccu-loom_"):
        # Daemon-computed ids (the alarm panels: ``openccu-loom_alarm_<area>``)
        # are deliberately NOT loom_-routing-scheme keys and never existed on
        # the CCU backend — there is nothing legacy to migrate. Prefixing them
        # orphaned the live entity and crash-looped setup once the correctly
        # keyed duplicate spawned (repaired in _async_migrate_loom_unique_ids).
        return None
    # Hub / internal / virtual-remote keys carried the entry_id suffix as
    # their prefix; swap it for the CCU serial suffix. Everything else
    # (devices, channels, custom DPs) carried no central prefix.
    entry_prefix = f"{entry_suffix}_"
    if key.startswith(entry_prefix):
        return f"{prefix}loom_{serial_suffix}_{key[len(entry_prefix) :]}"
    return f"{prefix}loom_{key}"


# A CUxD serial is ``CUX`` + a two-digit device type + a five-digit running
# number, so ``CUX2801001`` — the first "(28) System" device on essentially
# every install. The shape is what makes the family recognisable in a routing
# key regardless of what prefix precedes it (``calculated_``,
# ``week_profile_``, ``schedule_channel_switch_``).
_CUXD_KEY = re.compile(r"(?:^|_)cux\d{7}(?:_|$)")
# A CUxD event group with a central-id slot in front of the whole key. No backend
# declares this shape; the scoping pass below produced it up to 2.14.0b9 (#1480).
_CUXD_MISPLACED_EVENT_GROUP_KEY = re.compile(rf"^.+?_({_EVENT_GROUP_PREFIX}[a-z_]+_cux\d{{7}}(?:_\d+)?)$")


def _cuxd_event_group_repaired_unique_id(unique_id: str, *, namespace: str) -> str | None:
    """Drop a misplaced central-id slot from a CUxD event-group key, or ``None`` if there is none.

    The slot is dropped whatever its value, so a key written under an earlier
    CCU serial is repaired as well. ``namespace`` is that of
    :func:`_cuxd_scoped_unique_id`.
    """
    prefix = f"{DOMAIN}_{namespace}"
    if not unique_id.startswith(prefix):
        return None
    key = unique_id[len(prefix) :]
    if not namespace and key.startswith("loom_"):
        # A loom key on the direct-CCU path is not ours to touch here.
        return None
    if (match := _CUXD_MISPLACED_EVENT_GROUP_KEY.match(key)) is None:
        return None
    return f"{prefix}{match.group(1)}"


@callback
def _async_repair_cuxd_event_group_unique_ids(
    hass: HomeAssistant, entry: HomematicConfigEntry, *, namespace: str
) -> None:
    """Move CUxD event entities back onto the key their backend declares.

    Up to 2.14.0b9 the scoping pass put the central id in front of these keys,
    so the platform created a new entity beside the re-keyed one (#1480). Where
    several entries claim the same key, the oldest enabled one survives: the
    others were created beside it. It is the original unless the orphan sweep,
    which runs on the direct-CCU backend only, has already removed that one.
    """
    entity_registry = er.async_get(hass)
    misplaced: dict[str, list[er.RegistryEntry]] = {}
    for entity_entry in er.async_entries_for_config_entry(entity_registry, entry.entry_id):
        if (
            entity_entry.domain == "event"
            and (unique_id := _cuxd_event_group_repaired_unique_id(entity_entry.unique_id, namespace=namespace))
            is not None
        ):
            misplaced.setdefault(unique_id, []).append(entity_entry)

    for unique_id, claimants in misplaced.items():
        if (current_id := entity_registry.async_get_entity_id("event", DOMAIN, unique_id)) is not None and (
            current := entity_registry.async_get(current_id)
        ) is not None:
            if current.config_entry_id != entry.entry_id:
                # A second CCU with the same CUxD address owns the key; its entity is not ours to remove.
                _LOGGER.warning(
                    "Skipping CUxD event group repair, %s of another config entry holds %s", current_id, unique_id
                )
                continue
            claimants.append(current)
        survivor, *duplicates = sorted(claimants, key=lambda claimant: (claimant.disabled, claimant.created_at))
        for duplicate in duplicates:
            _LOGGER.warning(
                "Removing duplicate %s so %s can reclaim its unique_id %s",
                duplicate.entity_id,
                survivor.entity_id,
                unique_id,
            )
            entity_registry.async_remove(duplicate.entity_id)
        if survivor.unique_id != unique_id:
            _LOGGER.info("Repairing CUxD event group unique_id: %s -> %s", survivor.unique_id, unique_id)
            entity_registry.async_update_entity(survivor.entity_id, new_unique_id=unique_id)


def _cuxd_scoped_unique_id(unique_id: str, *, namespace: str, central_id: str) -> str | None:
    """Insert the central-id slot into a CUxD routing key, or ``None`` if not needed.

    CUxD hands out the same synthetic addresses on every CCU, so two CCUs
    bridged into one Home Assistant declared byte-identical unique_ids for
    their CUxD data points and HA kept only the first. aiohomematic 2026.8.7
    scopes the family by central id, as the daemon always had; every CUxD
    entity keyed before that adoption therefore has to move once.

    ``namespace`` is ``"loom_"`` on the openccu-loom backend and ``""`` on the
    direct-CCU one — the loom scheme carries the serial *after* its namespace
    (``loom_<serial>_cux…``) while aiohomematic carries the central id at the
    front (``<central>_cux…``).

    Event groups are left alone: their key ends in the channel unique_id, which
    both backends keep bare for a CUxD address.

    Idempotent: a key already carrying the slot is left alone, so this is safe
    on every setup rather than only the first after the upgrade.
    """
    prefix = f"{DOMAIN}_"
    if not unique_id.startswith(prefix):
        return None
    key = unique_id[len(prefix) :]
    if namespace:
        if not key.startswith(namespace):
            return None
        key = key[len(namespace) :]
    elif key.startswith("loom_"):
        # A loom key on the direct-CCU path is not ours to touch here.
        return None
    if key.startswith(_EVENT_GROUP_PREFIX) or not _CUXD_KEY.search(key):
        return None
    if key.startswith(f"{central_id}_"):  # already scoped
        return None
    return f"{prefix}{namespace}{central_id}_{key}"


async def _async_migrate_cuxd_unique_ids(
    hass: HomeAssistant, entry: HomematicConfigEntry, *, namespace: str, central_id: str
) -> None:
    """Scope CUxD entity unique_ids by the central id, once.

    Runs on both backends, because both inherited the unscoped key: the daemon
    always scoped CUxD, but the openccu-loom client rebuilds the keys the
    daemon does not stamp — custom data points, week profiles, the combined
    duration number, the device-update entity — through aiohomematic, and
    aiohomematic did not scope them until 2026.8.7. On the direct-CCU backend
    every CUxD entity is affected except the event groups, whose key carries no
    central-id slot on either backend.

    Without this the entities orphan: they keep their history, area and
    customisations in the registry while the platform spawns freshly keyed
    duplicates beside them, and the orphan-cleanup sweep eventually deletes
    the originals. An installation with no CUxD devices sees nothing happen.
    """
    if not central_id:
        return
    entity_registry = er.async_get(hass)

    @callback
    def _migrator(entity_entry: er.RegistryEntry) -> dict[str, str] | None:
        new_unique_id = _cuxd_scoped_unique_id(entity_entry.unique_id, namespace=namespace, central_id=central_id)
        if new_unique_id is None or new_unique_id == entity_entry.unique_id:
            return None
        # HA raises on a duplicate unique_id, which would abort the whole
        # migration and fail setup — skip instead (same guard as the other
        # passes). The duplicate is the one without history; it loses.
        if entity_registry.async_get_entity_id(entity_entry.domain, entity_entry.platform, new_unique_id):
            _LOGGER.warning(
                "Skipping CUxD unique_id migration, target already exists: %s -> %s",
                entity_entry.unique_id,
                new_unique_id,
            )
            return None
        _LOGGER.info(
            "Scoping CUxD unique_id by central: %s -> %s",
            entity_entry.unique_id,
            new_unique_id,
        )
        return {"new_unique_id": new_unique_id}

    await async_migrate_entries(hass, entry.entry_id, _migrator)


async def _async_migrate_loom_unique_ids(hass: HomeAssistant, entry: HomematicConfigEntry) -> None:
    """Rewrite legacy entity unique_ids to the loom/serial scheme.

    Runs once, early in setup, for the openccu-loom backend. A config entry
    switched from the CCU backend still holds aiohomematic-era keys in the
    entity registry; the loom backend produces canonical ``loom_`` keys, so
    without this rewrite every entity would orphan (losing history, area and
    customisations). The rewrite is purely string-level, idempotent, and
    scoped to this entry, so it is safe to run on every setup.
    """
    serial = entry.unique_id  # the config entry's HA unique_id is the CCU serial
    if not serial:
        _LOGGER.warning(
            "Skipping loom unique_id migration for %s: config entry has no serial",
            entry.data.get(CONF_INSTANCE_NAME),
        )
        return
    entry_suffix = entry.entry_id[-10:]
    serial_suffix = serial[-10:].lower()
    entity_registry = er.async_get(hass)

    # Repair the damage a pre-fix sweep did to alarm panels: it treated the
    # daemon-computed ``openccu-loom_alarm_<area>`` ids as legacy keys and
    # prefixed ``loom_`` — orphaning the original entity (which keeps the
    # user's entity_id, history, area and customisations) and crash-looping
    # setup with "unique id already in use" once the platform had spawned a
    # correctly keyed duplicate. Strip the wrong prefix back off; a duplicate
    # spawned in the meantime loses (it is the one without history).
    wrong_prefix = f"{DOMAIN}_loom_openccu-loom_"
    for entity_entry in list(er.async_entries_for_config_entry(entity_registry, entry.entry_id)):
        if not entity_entry.unique_id.startswith(wrong_prefix):
            continue
        corrected = f"{DOMAIN}_openccu-loom_{entity_entry.unique_id[len(wrong_prefix) :]}"
        duplicate_id = entity_registry.async_get_entity_id(entity_entry.domain, entity_entry.platform, corrected)
        if duplicate_id is not None and duplicate_id != entity_entry.entity_id:
            _LOGGER.warning(
                "Removing duplicate %s so %s can reclaim its unique_id %s",
                duplicate_id,
                entity_entry.entity_id,
                corrected,
            )
            entity_registry.async_remove(duplicate_id)
        _LOGGER.warning(
            "Repairing wrongly migrated alarm-panel unique_id: %s -> %s",
            entity_entry.unique_id,
            corrected,
        )
        entity_registry.async_update_entity(entity_entry.entity_id, new_unique_id=corrected)

    @callback
    def _migrator(entity_entry: er.RegistryEntry) -> dict[str, str] | None:
        new_unique_id = _loom_migrated_unique_id(
            entity_entry.unique_id,
            entry_suffix=entry_suffix,
            serial_suffix=serial_suffix,
        )
        if new_unique_id is None or new_unique_id == entity_entry.unique_id:
            return None
        # HA raises on a duplicate unique_id, which would abort the whole
        # migration and fail the config-entry setup — skip instead (same
        # guard as _async_realign_hub_unique_ids).
        if entity_registry.async_get_entity_id(entity_entry.domain, entity_entry.platform, new_unique_id):
            _LOGGER.warning(
                "Skipping loom unique_id migration, target already exists: %s -> %s",
                entity_entry.unique_id,
                new_unique_id,
            )
            return None
        _LOGGER.debug(
            "Migrating unique_id to loom scheme: %s -> %s",
            entity_entry.unique_id,
            new_unique_id,
        )
        return {"new_unique_id": new_unique_id}

    await async_migrate_entries(hass, entry.entry_id, _migrator)


def _aiohomematic_restored_unique_id(unique_id: str, *, forced_sensor: bool = False) -> str | None:
    """Strip the ``loom_`` namespace from an HA ``unique_id``.

    The inverse of :func:`_loom_migrated_unique_id`. Both backends now anchor
    hub / internal / virtual-remote entities on the CCU serial (see
    ``central_id`` in :mod:`.control_unit`), so the two schemes differ only by
    the ``loom_`` namespace and restoring a key is a plain prefix strip — the
    serial-anchored central-id slot is already correct, no swap needed.

    ``forced_sensor`` re-appends aiohomematic's ``_sensor`` suffix to a
    ``LEVEL`` key. The key alone cannot tell a forced sensor from any other
    ``LEVEL``, so the caller decides from the registry entry (sensor domain on
    an ``HmIP-eTRV`` / ``HmIP-HEATING`` device).

    Returns ``None`` when no rewrite applies: not one of our entities, or
    already in the aiohomematic scheme (no ``loom_`` namespace).
    """
    prefix = f"{DOMAIN}_"
    if not unique_id.startswith(prefix):
        return None
    key = unique_id[len(prefix) :]
    if not key.startswith("loom_"):  # idempotent: already aiohomematic-scheme
        return None
    body = key[len("loom_") :]
    if forced_sensor and body.endswith("_level"):
        body = f"{body}{_FORCED_SENSOR_SUFFIX}"
    return f"{prefix}{body}"


def _is_forced_sensor_entry(entity_entry: er.RegistryEntry, *, device_registry: dr.DeviceRegistry) -> bool:
    """Return whether a registry entry is a LEVEL that aiohomematic forces to a sensor."""
    if entity_entry.domain != "sensor" or entity_entry.device_id is None:
        return False
    device = device_registry.async_get(entity_entry.device_id)
    if not isinstance(device, dr.DeviceEntry) or device.model is None:
        return False
    return device.model.startswith(_FORCED_SENSOR_MODELS)


async def _async_restore_aiohomematic_unique_ids(hass: HomeAssistant, entry: HomematicConfigEntry) -> None:
    """Rewrite loom entity unique_ids back to the aiohomematic scheme.

    Runs once, early in setup, for the aiohomematic backend. A config entry
    switched back from the openccu-loom backend still holds canonical
    ``loom_`` keys in the entity registry; aiohomematic produces un-namespaced
    keys, so without this rewrite every entity would orphan (losing history,
    area and customisations). The inverse of
    :func:`_async_migrate_loom_unique_ids`, it is purely string-level,
    idempotent, and scoped to this entry, so it is safe to run on every setup.
    """

    entity_registry = er.async_get(hass)
    device_registry = dr.async_get(hass)

    @callback
    def _migrator(entity_entry: er.RegistryEntry) -> dict[str, str] | None:
        new_unique_id = _aiohomematic_restored_unique_id(
            entity_entry.unique_id,
            forced_sensor=_is_forced_sensor_entry(entity_entry, device_registry=device_registry),
        )
        if new_unique_id is None or new_unique_id == entity_entry.unique_id:
            return None
        # HA raises on a duplicate unique_id, which would abort the whole
        # migration and fail the config-entry setup — skip instead (same
        # guard as _async_realign_hub_unique_ids).
        if entity_registry.async_get_entity_id(entity_entry.domain, entity_entry.platform, new_unique_id):
            _LOGGER.warning(
                "Skipping aiohomematic unique_id restore, target already exists: %s -> %s",
                entity_entry.unique_id,
                new_unique_id,
            )
            return None
        _LOGGER.debug(
            "Restoring unique_id to aiohomematic scheme: %s -> %s",
            entity_entry.unique_id,
            new_unique_id,
        )
        return {"new_unique_id": new_unique_id}

    await async_migrate_entries(hass, entry.entry_id, _migrator)


async def _async_realign_hub_unique_ids(hass: HomeAssistant, entry: HomematicConfigEntry, *, central_id: str) -> None:
    """Force the central-id slot of every hub / virtual-remote registry key onto ``central_id``.

    Entry-scoped, idempotent and collision-safe. Hub / install-mode / program /
    sysvar / internal / virtual-remote keys (and the virtual-remote event groups)
    carry a central-id slot; this rewrites whatever value sits there onto the live
    ``central_id`` regardless of the old value, so a registry inherited from an
    earlier anchor (legacy ``entry_id[-10:]``, a prior serial, or a stale slot from
    a delete + re-add) realigns onto the live key instead of orphaning and being
    deleted by the orphan-cleanup sweep. Device / channel / custom-DP keys carry no
    slot and are left untouched.
    """
    entity_registry = er.async_get(hass)

    @callback
    def _migrator(entity_entry: er.RegistryEntry) -> dict[str, str] | None:
        new_unique_id = realign_hub_unique_id(entity_entry.unique_id, central_id=central_id)
        if new_unique_id is None or new_unique_id == entity_entry.unique_id:
            return None
        # A live-anchored entry may already exist (e.g. created under the live
        # anchor by an earlier setup); HA raises on a duplicate unique_id, so skip
        # rather than abort the whole migration.
        if entity_registry.async_get_entity_id(entity_entry.domain, entity_entry.platform, new_unique_id):
            _LOGGER.debug(
                "Skipping hub unique_id realign, target already exists: %s -> %s",
                entity_entry.unique_id,
                new_unique_id,
            )
            return None
        _LOGGER.debug(
            "Realigning hub unique_id onto the live central id: %s -> %s",
            entity_entry.unique_id,
            new_unique_id,
        )
        return {"new_unique_id": new_unique_id}

    await async_migrate_entries(hass, entry.entry_id, _migrator)


async def _async_migrate_aiohomematic_hub_unique_ids(hass: HomeAssistant, entry: HomematicConfigEntry) -> None:
    """Realign hub / virtual-remote unique_ids onto the live central id.

    aiohomematic anchors hub / sysvar / program / install-mode / internal /
    virtual-remote entities (and their event groups) on the central id — the CCU
    serial when known, else ``entry_id[-10:]`` (see ``central_id`` in
    :mod:`.control_unit`). A registry inherited from a different anchor (legacy
    ``entry_id``-prefixed keys, or a stale slot left by a delete + re-add) would
    otherwise no longer match the live keys, orphan, and be permanently deleted by
    the orphan-cleanup sweep. This one-time, entry-scoped, collision-safe rewrite
    runs early in setup, before entities are (re)created, and is a no-op once
    everything is on the live anchor. Device / channel keys carry no central slot
    and are left untouched.
    """
    central_id = (entry.unique_id or entry.entry_id)[-10:].lower()
    await _async_realign_hub_unique_ids(hass, entry, central_id=central_id)


async def _async_reanchor_hub_unique_ids_on_serial_change(
    hass: HomeAssistant, entry: HomematicConfigEntry, control: ControlUnit
) -> None:
    """Re-anchor hub unique_ids when the connected CCU serial has changed.

    The CCU serial (read from the radio module) anchors hub / sysvar /
    program / install-mode / internal / virtual-remote unique_ids and the
    config-entry identity. It is stable in normal operation but changes on a
    radio-module (Funkmodul) swap. When the freshly-connected serial differs
    from the stored one, this realigns those keys onto the new serial, updates
    the entry's unique_id and reloads so the running central rebuilds on the new
    anchor. A no-op when the serial is unchanged or unknown.

    A serial is only trusted from a fully running central, and a dummy serial
    (``<interface>_SN0815``) is never a radio-module swap: a start while the CCU
    is still booting can leave only CUxD connected, whose backend carries such a
    dummy serial (#3462).
    """
    old_serial = entry.unique_id
    new_serial = control.central.system_information.serial
    if not old_serial or not new_serial or new_serial.lower() == "unknown":
        return
    if control.central.state != CentralState.RUNNING or new_serial.endswith(f"_{DUMMY_SERIAL}"):
        return
    if new_serial.lower() == old_serial.lower():
        return

    _LOGGER.warning(
        "CCU serial for %s changed (%s -> %s); re-anchoring hub entities and reloading",
        entry.data.get(CONF_INSTANCE_NAME),
        old_serial,
        new_serial,
    )
    await _async_realign_hub_unique_ids(hass, entry, central_id=new_serial[-10:].lower())
    hass.config_entries.async_update_entry(entry, unique_id=new_serial)
    hass.config_entries.async_schedule_reload(entry.entry_id)


def _migrate_v11_extract_custom_ports(data: dict[str, Any]) -> dict[str, Any]:
    """Extract custom (non-default) ports from v11 config entry data."""
    custom_ports: dict[str, int] = {}
    if interfaces := data.get(CONF_INTERFACE):
        for interface_key, interface_config in interfaces.items():
            if isinstance(interface_config, dict) and CONF_PORT in interface_config:
                port = interface_config[CONF_PORT]
                # Get interface name - could be enum or string key
                interface_name = interface_key.value if hasattr(interface_key, "value") else str(interface_key)
                # Check if port is non-default (custom)
                if not is_interface_default_port(interface=interface_name, port=port):
                    custom_ports[interface_name] = port
    # Only add CONF_CUSTOM_PORTS if there are custom ports
    if custom_ports:
        data[CONF_CUSTOM_PORTS] = custom_ports
    return data


def _migrate_v14_remove_deprecated_optional_settings(data: dict[str, Any]) -> dict[str, Any]:
    """Remove deprecated OptionalSettings values from v14 config entry data."""
    # Remove deprecated OptionalSettings values that were removed in aiohomematic 2026.1.44
    # - ENABLE_LINKED_ENTITY_CLIMATE_ACTIVITY (now always enabled)
    # - USE_INTERFACE_CLIENT (legacy client removed)
    if CONF_ADVANCED_CONFIG in data and CONF_OPTIONAL_SETTINGS in data[CONF_ADVANCED_CONFIG]:
        valid_settings = {str(s) for s in OptionalSettings}
        current_settings = data[CONF_ADVANCED_CONFIG][CONF_OPTIONAL_SETTINGS]
        filtered_settings = [s for s in current_settings if s in valid_settings]
        if filtered_settings != current_settings:
            data[CONF_ADVANCED_CONFIG] = dict(data[CONF_ADVANCED_CONFIG])
            data[CONF_ADVANCED_CONFIG][CONF_OPTIONAL_SETTINGS] = filtered_settings
    return data


def _migrate_v1_to_v2_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v1 to v2: enable system notifications by default."""
    data[CONF_ENABLE_SYSTEM_NOTIFICATIONS] = True
    return data


def _migrate_v3_to_v4_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v3 to v4: introduce un-ignores list."""
    data[CONF_UN_IGNORES] = []
    return data


def _migrate_v6_to_v7_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v6 to v7: derive program scan from sysvar scan."""
    if data.get(CONF_ADVANCED_CONFIG):
        data[CONF_ADVANCED_CONFIG][CONF_ENABLE_PROGRAM_SCAN] = data[CONF_ADVANCED_CONFIG][CONF_ENABLE_SYSVAR_SCAN]
    return data


def _migrate_v2_unique_id(entry: HomematicConfigEntry) -> Callable[[er.RegistryEntry], dict[str, str] | None]:
    """Return entity-id migration callback used by v2->v3."""

    @callback
    def update_entity_unique_id(entity_entry: er.RegistryEntry) -> dict[str, str] | None:
        """Update unique ID of entity entry."""
        if entity_entry.unique_id.startswith(f"{DOMAIN}_bidcos_wir"):
            return {
                "new_unique_id": entity_entry.unique_id.replace(
                    f"{DOMAIN}_bidcos_wir",
                    f"{DOMAIN}_{entry.unique_id}_bidcos_wir",
                )
            }
        return None

    return update_entity_unique_id


def _migrate_v4_to_v5_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v4 to v5: collapse advanced settings and drop legacy keys."""
    advanced_config = {
        CONF_ENABLE_SYSVAR_SCAN: data.get(CONF_ENABLE_SYSVAR_SCAN, DEFAULT_ENABLE_SYSVAR_SCAN),
        CONF_SYS_SCAN_INTERVAL: data.get(CONF_SYS_SCAN_INTERVAL, DEFAULT_SYS_SCAN_INTERVAL),
        CONF_ENABLE_SYSTEM_NOTIFICATIONS: data.get(
            CONF_ENABLE_SYSTEM_NOTIFICATIONS, DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS
        ),
        CONF_UN_IGNORES: data.get(CONF_UN_IGNORES, DEFAULT_UN_IGNORES),
    }
    default_advanced_config = {
        CONF_ENABLE_SYSVAR_SCAN: DEFAULT_ENABLE_SYSVAR_SCAN,
        CONF_SYS_SCAN_INTERVAL: DEFAULT_SYS_SCAN_INTERVAL,
        CONF_ENABLE_SYSTEM_NOTIFICATIONS: DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS,
        CONF_UN_IGNORES: DEFAULT_UN_IGNORES,
    }
    data[CONF_ADVANCED_CONFIG] = {} if advanced_config == default_advanced_config else advanced_config

    for key in (CONF_ENABLE_SYSVAR_SCAN, CONF_SYS_SCAN_INTERVAL, CONF_ENABLE_SYSTEM_NOTIFICATIONS, CONF_UN_IGNORES):
        with contextlib.suppress(KeyError):
            del data[key]

    return data


def _migrate_v9_to_v10_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v9 to v10: rename callback_port to CONF_CALLBACK_PORT_XML_RPC."""
    if callback_port_xml_rpc := data.get("callback_port"):
        with contextlib.suppress(KeyError):
            del data["callback_port"]
        data[CONF_CALLBACK_PORT_XML_RPC] = callback_port_xml_rpc
    return data


def _migrate_v10_to_v11_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v10 to v11: drop delay_new_device_creation."""
    if CONF_ADVANCED_CONFIG in data:
        with contextlib.suppress(KeyError):
            del data[CONF_ADVANCED_CONFIG]["delay_new_device_creation"]
    return data


def _migrate_v12_to_v13_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v12 to v13: drop action_select_values from entry data."""
    with contextlib.suppress(KeyError):
        del data[CONF_ACTION_SELECT_VALUES]
    return data


def _migrate_v15_to_v16_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v15 to v16: introduce command throttle interval default."""
    if CONF_ADVANCED_CONFIG in data:
        data[CONF_ADVANCED_CONFIG][CONF_COMMAND_THROTTLE_INTERVAL] = DEFAULT_COMMAND_THROTTLE_INTERVAL
    return data


def _migrate_v16_to_v17_data(data: dict[str, Any]) -> dict[str, Any]:
    """Migrate config entry data from v16 to v17: drop legacy enable_config_panel key."""
    if CONF_ADVANCED_CONFIG in data:
        # Panel is now enabled by default
        data[CONF_ADVANCED_CONFIG].pop("enable_config_panel", None)
    return data


def _migrate_v17_to_v18_data(data: dict[str, Any]) -> dict[str, Any]:
    """
    Migrate config entry data from v17 to v18: drop the other backend's credentials.

    An in-place backend switch used to carry the previous backend's
    credentials along. A loom entry reaching its daemon through an
    openccu-lite box then failed to set up, because the box token came with a
    second credential. A box account of an earlier release stays: setup sends
    such an entry through reauthentication.
    """
    stale: tuple[str, ...]
    if data.get(CONF_BACKEND) != BACKEND_LOOM:
        stale = LOOM_CREDENTIAL_KEYS
    elif data.get(CONF_LOOM_BOX_TOKEN):
        stale = (*CCU_CREDENTIAL_KEYS, CONF_LOOM_TOKEN)
    else:
        stale = CCU_CREDENTIAL_KEYS
    for key in stale:
        data.pop(key, None)
    return data


def _migrate_v18_1_to_v18_2_data(data: dict[str, Any]) -> dict[str, Any]:
    """
    Migrate config entry data from v18.1 to v18.2: write the TLS settings of a loom entry out.

    An absent key used to mean "off" on the loom backend and now means "on".
    The entry keeps the connection it has.
    """
    if data.get(CONF_BACKEND) == BACKEND_LOOM:
        data.setdefault(CONF_TLS, False)
        data.setdefault(CONF_VERIFY_TLS, False)
    return data


# Dispatch table for pure data-only migrations (no hass / async work).
# Each entry maps from-version -> data transformer. The to-version is always from + 1.
_DATA_MIGRATIONS: dict[int, Callable[[dict[str, Any]], dict[str, Any]]] = {
    1: _migrate_v1_to_v2_data,
    3: _migrate_v3_to_v4_data,
    6: _migrate_v6_to_v7_data,
    9: _migrate_v9_to_v10_data,
    10: _migrate_v10_to_v11_data,
    11: _migrate_v11_extract_custom_ports,
    12: _migrate_v12_to_v13_data,
    14: _migrate_v14_remove_deprecated_optional_settings,
    15: _migrate_v15_to_v16_data,
    16: _migrate_v16_to_v17_data,
    17: _migrate_v17_to_v18_data,
}

# Versions whose only side effect is calling cleanup_files() before bumping the version.
_CLEANUP_FILE_VERSIONS = frozenset({5, 7, 8})


async def async_migrate_entry(hass: HomeAssistant, entry: HomematicConfigEntry) -> bool:
    """Migrate old entry."""
    _LOGGER.debug("Migrating from version %s", entry.version)

    while entry.version < ENTRY_VERSION:
        version = entry.version
        if migrator := _DATA_MIGRATIONS.get(version):
            data = migrator(dict(entry.data))
            hass.config_entries.async_update_entry(entry, version=version + 1, data=data)
        elif version in _CLEANUP_FILE_VERSIONS:
            cleanup_files(
                central_name=cleanup_instance_name(instance_name=entry.data[CONF_INSTANCE_NAME]),
                storage_directory=get_storage_directory(hass=hass),
            )
            hass.config_entries.async_update_entry(entry, version=version + 1, data=dict(entry.data))
        elif version == 2:
            await async_migrate_entries(hass, entry.entry_id, _migrate_v2_unique_id(entry))
            hass.config_entries.async_update_entry(entry, version=3)
        elif version == 4:
            data = _migrate_v4_to_v5_data(data=dict(entry.data))
            cleanup_files(
                central_name=cleanup_instance_name(instance_name=entry.data[CONF_INSTANCE_NAME]),
                storage_directory=get_storage_directory(hass=hass),
            )
            hass.config_entries.async_update_entry(entry, version=5, data=data)
        elif version == 13:
            # Migrate event entity unique_ids from channel-based to event_group-based format
            await _async_migrate_event_entity_unique_ids(hass=hass, entry=entry)
            hass.config_entries.async_update_entry(entry, version=14)
        else:
            break  # Unknown version - stop migrating to avoid infinite loop

    if entry.version == ENTRY_VERSION and entry.minor_version < ENTRY_MINOR_VERSION:
        hass.config_entries.async_update_entry(
            entry, minor_version=ENTRY_MINOR_VERSION, data=_migrate_v18_1_to_v18_2_data(dict(entry.data))
        )

    _LOGGER.info("Migration to version %s successful", entry.version)
    return True
