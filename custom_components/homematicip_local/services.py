"""Module with aiohomematic services."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from datetime import datetime
from inspect import isawaitable
import logging
from typing import TYPE_CHECKING, Any, Final, cast

import probatio as vol
from pydantic import ValidationError

from aiohomematic.const import ForcedDeviceAvailability, ParamsetKey, ScheduleProfile, WeekdayStr
from aiohomematic.exceptions import BaseHomematicException
from aiohomematic.interfaces import ClimateWeekProfileDataPointProtocol, DeviceProtocol
from aiohomematic.model.schedule_models import ClimateWeekdaySchedule
from aiohomematic.support import to_bool
from aiohomematic.support.address import get_device_address
from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.components.climate.const import DOMAIN as CLIMATE_DOMAIN
from homeassistant.components.cover.const import DOMAIN as COVER_DOMAIN
from homeassistant.components.light.const import DOMAIN as LIGHT_DOMAIN
from homeassistant.components.siren.const import DOMAIN as SIREN_DOMAIN
from homeassistant.components.switch.const import DOMAIN as SWITCH_DOMAIN
from homeassistant.components.valve.const import DOMAIN as VALVE_DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_DEVICE_ID, Platform
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.service import (
    async_register_admin_service,
    async_register_platform_entity_service,
    verify_domain_control,
)

from .backup_files import async_save_backup
from .const import DOMAIN, HmipLocalServices
from .control_unit import ControlUnit
from .permissions import (
    SCOPE_DEVICE_CONFIG,
    SCOPE_SCHEDULE_EDIT,
    async_check_device_access,
    check_service_permission,
    is_configuration_paramset,
    is_configuration_value,
    is_lock_or_door_command,
    is_one_time_command,
)
from .support import (
    LOOM_ADMIN_ROLE_HINT,
    MAX_DISPLAY_TEXT_LENGTH,
    get_device_address_from_identifiers,
    loom_forbidden_error,
    validate_channel_address,
    validate_channel_no,
    validate_device_address,
    validate_duration,
    validate_parameter_name,
    validate_paramset_key,
    validate_temperature,
    validate_wait_for,
)

if TYPE_CHECKING:
    from . import HomematicConfigEntry

_LOGGER = logging.getLogger(__name__)

ATTR_ALIGNMENT: Final = "alignment"
ATTR_AVAILABLE_ALIGNMENTS: Final = "available_alignments"
ATTR_AVAILABLE_BACKGROUND_COLORS: Final = "available_background_colors"
ATTR_AVAILABLE_COLORS: Final = "available_colors"
ATTR_AVAILABLE_ICONS: Final = "available_icons"
ATTR_AVAILABLE_SOUNDFILES: Final = "available_soundfiles"
ATTR_AVAILABLE_SOUNDS: Final = "available_sounds"
ATTR_AVAILABLE_TEXT_COLORS: Final = "available_text_colors"
ATTR_AWAY_END: Final = "end"
ATTR_AWAY_HOURS: Final = "hours"
ATTR_AWAY_START: Final = "start"
ATTR_AWAY_TEMPERATURE: Final = "away_temperature"
ATTR_BACKGROUND_COLOR: Final = "background_color"
ATTR_BASE_TEMPERATURE: Final = "base_temperature"
ATTR_BRIGHTNESS: Final = "brightness"
ATTR_BURST_LIMIT_WARNING: Final = "burst_limit_warning"
ATTR_COLOR: Final = "color"
ATTR_CURRENT_LINES: Final = "current_lines"
ATTR_CURRENT_SOUNDFILE: Final = "current_soundfile"
ATTR_DISPLAY_ID: Final = "display_id"
ATTR_DURATION: Final = "duration"
ATTR_FLASH_TIME: Final = "flash_time"
ATTR_HS_COLOR: Final = "hs_color"
ATTR_ICON: Final = "icon"
ATTR_LIGHT: Final = "light"
ATTR_ON_TIME: Final = "on_time"
ATTR_POSITION: Final = "position"
ATTR_PROFILE: Final = "profile"
ATTR_RAMP_TIME: Final = "ramp_time"
ATTR_REPEAT: Final = "repeat"
ATTR_SCHEDULE_DATA: Final = "schedule_data"
ATTR_REPETITIONS: Final = "repetitions"
ATTR_SIMPLE_PROFILE_DATA: Final = "simple_profile_data"
ATTR_SIMPLE_WEEKDAY_LIST: Final = "simple_weekday_list"
ATTR_SOUND: Final = "sound"
ATTR_SOUNDFILE: Final = "soundfile"
ATTR_SOURCE_PROFILE: Final = "source_profile"
ATTR_HAS_ICONS: Final = "has_icons"
ATTR_HAS_SOUNDFILES: Final = "has_soundfiles"
ATTR_HAS_SOUNDS: Final = "has_sounds"
ATTR_TARGET_DEVICE_ID: Final = "target_device_id"
ATTR_TARGET_PROFILE: Final = "target_profile"
ATTR_TEXT: Final = "text"
ATTR_TEXT_COLOR: Final = "text_color"
ATTR_TILT_POSITION: Final = "tilt_position"
ATTR_TONE: Final = "tone"
ATTR_VOLUME: Final = "volume"
ATTR_WEEKDAY: Final = "weekday"

CONF_ADDRESS: Final = "address"
CONF_CHANNEL: Final = "channel"
CONF_CHANNEL_ADDRESS: Final = "channel_address"
CONF_DEVICE_ADDRESS: Final = "device_address"
CONF_DESCRIPTION: Final = "description"
CONF_ENTRY_ID: Final = "entry_id"
CONF_INTERFACE_ID: Final = "interface_id"
CONF_NAME: Final = "name"
CONF_ON_TIME: Final = "on_time"
CONF_PARAMETER: Final = "parameter"
CONF_PARAMSET: Final = "paramset"
CONF_PARAMSET_KEY: Final = "paramset_key"
CONF_RANDOMIZE_OUTPUT: Final = "randomize_output"
CONF_RECEIVER_CHANNEL_ADDRESS: Final = "receiver_channel_address"
CONF_RX_MODE: Final = "rx_mode"
CONF_SENDER_CHANNEL_ADDRESS: Final = "sender_channel_address"
CONF_TIME: Final = "time"
CONF_VALUE: Final = "value"
CONF_VALUE_TYPE: Final = "value_type"
CONF_RETRY: Final = "retry"
CONF_WAIT_FOR_CALLBACK: Final = "wait_for_callback"

DEFAULT_CHANNEL: Final = 1
# aiohomematic ends a session recording after ten minutes at the latest.
MAX_RECORDING_SECONDS: Final = 600

BASE_SCHEMA_DEVICE = vol.Schema(
    {
        vol.Optional(CONF_DEVICE_ID): cv.string,
        vol.Optional(CONF_DEVICE_ADDRESS): validate_device_address,
    }
)

# Schedule schemas (device-based) — content validation is delegated to aiohomematic Pydantic models
SCHEMA_GET_SCHEDULE = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE,
)

SCHEMA_SET_SCHEDULE = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(ATTR_SCHEDULE_DATA): dict,
        }
    ),
)

SCHEMA_GET_SCHEDULE_PROFILE = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(ATTR_PROFILE): cv.string,
        }
    ),
)

SCHEMA_GET_SCHEDULE_WEEKDAY = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(ATTR_PROFILE): cv.string,
            vol.Required(ATTR_WEEKDAY): cv.string,
        }
    ),
)

SCHEMA_SET_SCHEDULE_PROFILE = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(ATTR_PROFILE): cv.string,
            vol.Required(ATTR_SIMPLE_PROFILE_DATA): dict,
        }
    ),
)

SCHEMA_SET_SCHEDULE_WEEKDAY = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(ATTR_PROFILE): cv.string,
            vol.Required(ATTR_WEEKDAY): cv.string,
            vol.Required(ATTR_BASE_TEMPERATURE): validate_temperature,
            vol.Required(ATTR_SIMPLE_WEEKDAY_LIST): list,
        }
    ),
)

SCHEMA_COPY_SCHEDULE = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(ATTR_TARGET_DEVICE_ID): cv.string,
        }
    ),
)

SCHEMA_COPY_SCHEDULE_PROFILE = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(ATTR_SOURCE_PROFILE): cv.string,
            vol.Required(ATTR_TARGET_PROFILE): cv.string,
            vol.Optional(ATTR_TARGET_DEVICE_ID): cv.string,
        }
    ),
)

SCHEMA_ADD_LINK = vol.All(
    {
        vol.Required(CONF_RECEIVER_CHANNEL_ADDRESS): validate_channel_address,
        vol.Required(CONF_SENDER_CHANNEL_ADDRESS): validate_channel_address,
        vol.Optional(CONF_NAME): cv.string,
        vol.Optional(CONF_DESCRIPTION): cv.string,
    }
)

SCHEMA_CREATE_CENTRAL_LINKS = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_ENTRY_ID),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_ENTRY_ID),
    vol.Schema(
        {
            vol.Optional(CONF_ENTRY_ID): cv.string,
            vol.Optional(CONF_DEVICE_ID): cv.string,
        }
    ),
)

SCHEMA_CLEAR_CACHE = vol.Schema(
    {
        vol.Required(CONF_ENTRY_ID): cv.string,
    }
)

SCHEMA_CONFIRM_ALL_DELAYED_DEVICES = vol.Schema(
    {
        vol.Required(CONF_ENTRY_ID): cv.string,
    }
)

SCHEMA_CREATE_CCU_BACKUP = vol.Schema(
    {
        vol.Required(CONF_ENTRY_ID): cv.string,
    }
)

SCHEMA_EXPORT_DEVICE_DEFINITION = vol.Schema(
    {
        vol.Required(CONF_DEVICE_ID): cv.string,
    }
)

SCHEMA_FETCH_SYSTEM_VARIABLES = vol.Schema(
    {
        vol.Required(CONF_ENTRY_ID): cv.string,
    }
)

SCHEMA_FORCE_DEVICE_AVAILABILITY = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE,
)

SCHEMA_RELOAD_DEVICE_CONFIG = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE,
)

SCHEMA_RELOAD_CHANNEL_CONFIG = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Optional(CONF_CHANNEL): validate_channel_no,
        }
    ),
)

SCHEMA_GET_DEVICE_VALUE = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(CONF_CHANNEL, default=DEFAULT_CHANNEL): validate_channel_no,
            vol.Required(CONF_PARAMETER): vol.All(cv.string, vol.Upper, validate_parameter_name),
        }
    ),
)

SCHEMA_GET_LINK_PEERS = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Optional(CONF_CHANNEL): validate_channel_no,
        }
    ),
)

SCHEMA_GET_LINK_PARAMSET = vol.All(
    {
        vol.Optional(CONF_RECEIVER_CHANNEL_ADDRESS): validate_channel_address,
        vol.Optional(CONF_SENDER_CHANNEL_ADDRESS): validate_channel_address,
    }
)

SCHEMA_GET_PARAMSET = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Optional(CONF_CHANNEL): validate_channel_no,
            vol.Required(CONF_PARAMSET_KEY): vol.All(validate_paramset_key, vol.In(["MASTER", "VALUES"])),
        }
    ),
)

SCHEMA_GET_VARIABLE_VALUE = vol.Schema(
    {
        vol.Required(CONF_ENTRY_ID): cv.string,
        vol.Required(CONF_NAME): cv.string,
    }
)

SCHEMA_RECORD_SESSION = vol.Schema(
    {
        vol.Required(CONF_ENTRY_ID): cv.string,
        vol.Required(CONF_ON_TIME): vol.All(vol.Coerce(int), vol.Range(min=1, max=MAX_RECORDING_SECONDS)),
        vol.Required(CONF_RANDOMIZE_OUTPUT): cv.boolean,
    }
)

SCHEMA_REMOVE_CENTRAL_LINKS = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_ENTRY_ID),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_ENTRY_ID),
    vol.Schema(
        {
            vol.Optional(CONF_ENTRY_ID): cv.string,
            vol.Optional(CONF_DEVICE_ID): cv.string,
        }
    ),
)

SCHEMA_REMOVE_LINK = vol.All(
    {
        vol.Required(CONF_RECEIVER_CHANNEL_ADDRESS): validate_channel_address,
        vol.Required(CONF_SENDER_CHANNEL_ADDRESS): validate_channel_address,
    }
)

SCHEMA_SET_VARIABLE_VALUE = vol.Schema(
    {
        vol.Required(CONF_ENTRY_ID): cv.string,
        vol.Required(CONF_NAME): cv.string,
        vol.Required(CONF_VALUE): cv.match_all,
    }
)

SCHEMA_SET_DEVICE_VALUE = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Required(CONF_CHANNEL, default=DEFAULT_CHANNEL): validate_channel_no,
            vol.Required(CONF_PARAMETER): vol.All(cv.string, vol.Upper, validate_parameter_name),
            vol.Required(CONF_VALUE): cv.match_all,
            vol.Optional(CONF_WAIT_FOR_CALLBACK): validate_wait_for,
            vol.Optional(CONF_VALUE_TYPE): vol.In(["boolean", "dateTime.iso8601", "double", "int", "string"]),
            vol.Optional(CONF_RX_MODE): vol.All(cv.string, vol.Upper),
            vol.Optional(CONF_RETRY): cv.boolean,
        }
    ),
)

SCHEMA_PUT_LINK_PARAMSET = vol.All(
    {
        vol.Optional(CONF_RECEIVER_CHANNEL_ADDRESS): validate_channel_address,
        vol.Optional(CONF_SENDER_CHANNEL_ADDRESS): validate_channel_address,
        vol.Required(CONF_PARAMSET): dict,
        vol.Optional(CONF_RX_MODE): vol.All(cv.string, vol.Upper),
        vol.Optional(CONF_RETRY, default=True): cv.boolean,
    }
)

SCHEMA_PUT_PARAMSET = vol.All(
    cv.has_at_least_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    cv.has_at_most_one_key(CONF_DEVICE_ID, CONF_DEVICE_ADDRESS),
    BASE_SCHEMA_DEVICE.extend(
        {
            vol.Optional(CONF_CHANNEL): validate_channel_no,
            vol.Required(CONF_PARAMSET_KEY): vol.All(validate_paramset_key, vol.In(["MASTER", "VALUES"])),
            vol.Required(CONF_PARAMSET): dict,
            vol.Optional(CONF_WAIT_FOR_CALLBACK): validate_wait_for,
            vol.Optional(CONF_RX_MODE): vol.All(cv.string, vol.Upper),
            vol.Optional(CONF_RETRY): cv.boolean,
        }
    ),
)

SCHEMA_UPDATE_DEVICE_FIRMWARE_DATA = vol.Schema(
    {
        vol.Required(CONF_ENTRY_ID): cv.string,
    }
)


async def async_setup_services(hass: HomeAssistant) -> None:
    """Create the aiohomematic services."""
    # NOTE: Services may be registered multiple times if multiple config entries exist
    # This is intentional - Home Assistant handles this gracefully

    service_dispatch: dict[str, Callable[..., Awaitable[ServiceResponse]]] = {
        HmipLocalServices.ADD_LINK: _async_service_add_link,
        HmipLocalServices.CLEAR_CACHE: _async_service_clear_cache,
        HmipLocalServices.CONFIRM_ALL_DELAYED_DEVICES: _async_service_confirm_all_delayed_devices,
        HmipLocalServices.COPY_SCHEDULE: _async_service_copy_schedule,
        HmipLocalServices.COPY_SCHEDULE_PROFILE: _async_service_copy_schedule_profile,
        HmipLocalServices.CREATE_CCU_BACKUP: _async_service_create_ccu_backup,
        HmipLocalServices.CREATE_CENTRAL_LINKS: _async_service_create_central_link,
        HmipLocalServices.EXPORT_DEVICE_DEFINITION: _async_service_export_device_definition,
        HmipLocalServices.FETCH_SYSTEM_VARIABLES: _async_service_fetch_system_variables,
        HmipLocalServices.FORCE_DEVICE_AVAILABILITY: _async_service_force_device_availability,
        HmipLocalServices.GET_DEVICE_VALUE: _async_service_get_device_value,
        HmipLocalServices.GET_LINK_PARAMSET: _async_service_get_link_paramset,
        HmipLocalServices.GET_LINK_PEERS: _async_service_get_link_peers,
        HmipLocalServices.GET_PARAMSET: _async_service_get_paramset,
        HmipLocalServices.GET_SCHEDULE: _async_service_get_schedule,
        HmipLocalServices.GET_SCHEDULE_PROFILE: _async_service_get_schedule_profile,
        HmipLocalServices.GET_SCHEDULE_WEEKDAY: _async_service_get_schedule_weekday,
        HmipLocalServices.GET_VARIABLE_VALUE: _async_service_get_variable_value,
        HmipLocalServices.PUT_LINK_PARAMSET: _async_service_put_link_paramset,
        HmipLocalServices.PUT_PARAMSET: _async_service_put_paramset,
        HmipLocalServices.RECORD_SESSION: _async_service_record_session,
        HmipLocalServices.RELOAD_CHANNEL_CONFIG: _async_service_reload_channel_config,
        HmipLocalServices.RELOAD_DEVICE_CONFIG: _async_service_reload_device_config,
        HmipLocalServices.REMOVE_CENTRAL_LINKS: _async_service_remove_central_link,
        HmipLocalServices.REMOVE_LINK: _async_service_remove_link,
        HmipLocalServices.SET_DEVICE_VALUE: _async_service_set_device_value,
        HmipLocalServices.SET_SCHEDULE: _async_service_set_schedule,
        HmipLocalServices.SET_SCHEDULE_PROFILE: _async_service_set_schedule_profile,
        HmipLocalServices.SET_SCHEDULE_WEEKDAY: _async_service_set_schedule_weekday,
        HmipLocalServices.SET_VARIABLE_VALUE: _async_service_set_variable_value,
        HmipLocalServices.UPDATE_DEVICE_FIRMWARE_DATA: _async_service_update_device_firmware_data,
    }

    @verify_domain_control(DOMAIN)
    async def async_call_hmip_local_service(service: ServiceCall) -> ServiceResponse:
        """Call correct Homematic(IP) Local for OpenCCU service."""
        if handler := service_dispatch.get(service.service):
            return await handler(hass=hass, service=service)
        return None

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.ADD_LINK,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_ADD_LINK,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.CREATE_CENTRAL_LINKS,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_CREATE_CENTRAL_LINKS,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.CLEAR_CACHE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_CLEAR_CACHE,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.CONFIRM_ALL_DELAYED_DEVICES,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_CONFIRM_ALL_DELAYED_DEVICES,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.CREATE_CCU_BACKUP,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_CREATE_CCU_BACKUP,
        supports_response=SupportsResponse.ONLY,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.EXPORT_DEVICE_DEFINITION,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_EXPORT_DEVICE_DEFINITION,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.FETCH_SYSTEM_VARIABLES,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_FETCH_SYSTEM_VARIABLES,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.FORCE_DEVICE_AVAILABILITY,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_FORCE_DEVICE_AVAILABILITY,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.RELOAD_DEVICE_CONFIG,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_RELOAD_DEVICE_CONFIG,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.RELOAD_CHANNEL_CONFIG,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_RELOAD_CHANNEL_CONFIG,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.GET_DEVICE_VALUE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_GET_DEVICE_VALUE,
        supports_response=SupportsResponse.OPTIONAL,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.GET_LINK_PEERS,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_GET_LINK_PEERS,
        supports_response=SupportsResponse.OPTIONAL,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.GET_LINK_PARAMSET,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_GET_LINK_PARAMSET,
        supports_response=SupportsResponse.OPTIONAL,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.GET_PARAMSET,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_GET_PARAMSET,
        supports_response=SupportsResponse.OPTIONAL,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.GET_VARIABLE_VALUE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_GET_VARIABLE_VALUE,
        supports_response=SupportsResponse.OPTIONAL,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.RECORD_SESSION,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_RECORD_SESSION,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.REMOVE_CENTRAL_LINKS,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_REMOVE_CENTRAL_LINKS,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.REMOVE_LINK,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_REMOVE_LINK,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.SET_VARIABLE_VALUE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_SET_VARIABLE_VALUE,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.SET_DEVICE_VALUE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_SET_DEVICE_VALUE,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.PUT_LINK_PARAMSET,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_PUT_LINK_PARAMSET,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.PUT_PARAMSET,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_PUT_PARAMSET,
    )

    async_register_admin_service(
        hass=hass,
        domain=DOMAIN,
        service=HmipLocalServices.UPDATE_DEVICE_FIRMWARE_DATA,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_UPDATE_DEVICE_FIRMWARE_DATA,
    )

    ############################## Platform specific registrations ##############################

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.ENABLE_AWAY_MODE_BY_CALENDAR,
        entity_domain=CLIMATE_DOMAIN,
        schema={
            vol.Optional(ATTR_AWAY_START): cv.datetime,
            vol.Required(ATTR_AWAY_END): cv.datetime,
            vol.Required(ATTR_AWAY_TEMPERATURE, default=18.0): vol.All(vol.Coerce(float), vol.Range(min=5.0, max=30.5)),
        },
        func="async_enable_away_mode_by_calendar",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.ENABLE_AWAY_MODE_BY_DURATION,
        entity_domain=CLIMATE_DOMAIN,
        schema={
            vol.Required(ATTR_AWAY_HOURS): cv.positive_int,
            vol.Required(ATTR_AWAY_TEMPERATURE, default=18.0): vol.All(vol.Coerce(float), vol.Range(min=5.0, max=30.5)),
        },
        func="async_enable_away_mode_by_duration",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.DISABLE_AWAY_MODE,
        entity_domain=CLIMATE_DOMAIN,
        schema={},
        func="async_disable_away_mode",
    )

    # Device-based schedule services
    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.GET_SCHEDULE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_GET_SCHEDULE,
        supports_response=SupportsResponse.OPTIONAL,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.SET_SCHEDULE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_SET_SCHEDULE,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.GET_SCHEDULE_PROFILE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_GET_SCHEDULE_PROFILE,
        supports_response=SupportsResponse.OPTIONAL,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.GET_SCHEDULE_WEEKDAY,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_GET_SCHEDULE_WEEKDAY,
        supports_response=SupportsResponse.OPTIONAL,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.SET_SCHEDULE_PROFILE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_SET_SCHEDULE_PROFILE,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.SET_SCHEDULE_WEEKDAY,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_SET_SCHEDULE_WEEKDAY,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.COPY_SCHEDULE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_COPY_SCHEDULE,
    )

    hass.services.async_register(
        domain=DOMAIN,
        service=HmipLocalServices.COPY_SCHEDULE_PROFILE,
        service_func=async_call_hmip_local_service,
        schema=SCHEMA_COPY_SCHEDULE_PROFILE,
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.SET_COVER_COMBINED_POSITION,
        entity_domain=COVER_DOMAIN,
        schema={
            vol.Required(ATTR_POSITION): vol.All(vol.Coerce(int), vol.Range(min=0, max=100)),
            vol.Optional(ATTR_TILT_POSITION): vol.All(vol.Coerce(int), vol.Range(min=0, max=100)),
            vol.Optional(CONF_WAIT_FOR_CALLBACK): cv.positive_int,
        },
        func="async_set_cover_combined_position",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.LIGHT_SET_ON_TIME,
        entity_domain=LIGHT_DOMAIN,
        schema={vol.Required(ATTR_ON_TIME): vol.All(vol.Coerce(int), vol.Range(min=-1, max=8580000))},
        func="async_set_on_time",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.TURN_ON_SIREN,
        entity_domain=SIREN_DOMAIN,
        schema={
            vol.Optional(ATTR_TONE): cv.string,
            vol.Optional(ATTR_LIGHT): cv.string,
            vol.Optional(ATTR_DURATION): cv.positive_int,
        },
        func="async_turn_on",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.PLAY_SOUND,
        entity_domain=SIREN_DOMAIN,
        schema={
            vol.Optional(ATTR_SOUNDFILE): cv.string,
            vol.Optional(ATTR_VOLUME): vol.All(vol.Coerce(float), vol.Range(min=0.0, max=1.0)),
            vol.Optional(ATTR_ON_TIME): validate_duration,
            vol.Optional(ATTR_RAMP_TIME): validate_duration,
            vol.Optional(ATTR_REPETITIONS): vol.All(vol.Coerce(int), vol.Range(min=-1, max=14)),
        },
        func="async_play_sound",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.STOP_SOUND,
        entity_domain=SIREN_DOMAIN,
        schema={},
        func="async_stop_sound",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.SET_SOUND_LED,
        entity_domain=LIGHT_DOMAIN,
        schema={
            vol.Optional(ATTR_COLOR): vol.In(
                ["black", "blue", "green", "turquoise", "red", "purple", "yellow", "white"]
            ),
            vol.Optional(ATTR_BRIGHTNESS): vol.All(vol.Coerce(int), vol.Range(min=0, max=255)),
            vol.Optional(ATTR_ON_TIME): validate_duration,
            vol.Optional(ATTR_RAMP_TIME): validate_duration,
            vol.Optional(ATTR_REPETITIONS): vol.All(vol.Coerce(int), vol.Range(min=-1, max=14)),
            vol.Optional(ATTR_FLASH_TIME): vol.All(vol.Coerce(int), vol.Range(min=0, max=5000)),
        },
        func="async_set_led",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.SWITCH_SET_ON_TIME,
        entity_domain=SWITCH_DOMAIN,
        schema={vol.Required(ATTR_ON_TIME): vol.All(vol.Coerce(int), vol.Range(min=-1, max=8580000))},
        func="async_set_on_time",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.VALVE_SET_ON_TIME,
        entity_domain=VALVE_DOMAIN,
        schema={vol.Required(ATTR_ON_TIME): vol.All(vol.Coerce(int), vol.Range(min=-1, max=8580000))},
        func="async_set_on_time",
    )

    # Text Display services (HmIP-WRCD)
    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.SEND_TEXT_DISPLAY,
        entity_domain=Platform.NOTIFY,
        schema={
            vol.Required(ATTR_TEXT): vol.All(cv.string, vol.Length(max=MAX_DISPLAY_TEXT_LENGTH)),
            vol.Optional(ATTR_ICON): cv.string,
            vol.Optional(ATTR_BACKGROUND_COLOR): cv.string,
            vol.Optional(ATTR_TEXT_COLOR): cv.string,
            vol.Optional(ATTR_ALIGNMENT): cv.string,
            vol.Optional(ATTR_DISPLAY_ID): vol.All(vol.Coerce(int), vol.Range(min=1, max=5)),
            vol.Optional(ATTR_SOUND): cv.string,
            vol.Optional(ATTR_REPEAT): vol.All(vol.Coerce(int), vol.Range(min=0, max=14)),
        },
        func="async_send_text_display",
    )

    async_register_platform_entity_service(
        hass=hass,
        service_domain=DOMAIN,
        service_name=HmipLocalServices.CLEAR_TEXT_DISPLAY,
        entity_domain=Platform.NOTIFY,
        schema={},
        func="async_clear_text_display",
    )


async def async_unload_services(hass: HomeAssistant) -> None:
    """Unload Homematic(IP) Local for OpenCCU services."""
    if len(async_get_loaded_config_entries(hass=hass)) > 0:
        return

    for hmip_local_service in HmipLocalServices:
        hass.services.async_remove(domain=DOMAIN, service=hmip_local_service)


async def _async_service_add_link(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to call the addLink method for link creation on a Homematic(IP) Local for OpenCCU connection."""
    sender_channel_address = service.data[CONF_SENDER_CHANNEL_ADDRESS]
    receiver_channel_address = service.data[CONF_RECEIVER_CHANNEL_ADDRESS]
    name = service.data.get(CONF_NAME, f"{sender_channel_address} -> {receiver_channel_address}")
    description = service.data.get(CONF_DESCRIPTION, "created by HA")

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        try:
            await hm_device.client.add_link(
                sender_address=sender_channel_address,
                receiver_address=receiver_channel_address,
                name=name,
                description=description,
            )
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
        _LOGGER.debug("Called add_link")


async def _async_service_create_central_link(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to create central links for Homematic(IP) Local for OpenCCU devices."""
    try:
        if (entry_id := service.data.get(CONF_ENTRY_ID)) is not None and (
            control := _async_get_control_unit(hass=hass, entry_id=entry_id)
        ) is not None:
            await control.central.device_coordinator.create_central_links()
        elif hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
            await hm_device.create_central_links()
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
    _LOGGER.debug("Called create_central_links")


async def _async_service_remove_central_link(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to remove central links for Homematic(IP) Local for OpenCCU devices."""
    try:
        if (entry_id := service.data.get(CONF_ENTRY_ID)) is not None and (
            control := _async_get_control_unit(hass=hass, entry_id=entry_id)
        ) is not None:
            await control.central.device_coordinator.remove_central_links()
        elif hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
            await hm_device.remove_central_links()
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
    _LOGGER.debug("Called remove_central_links")


async def _async_service_remove_link(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to call the removeLink method for link removal on a Homematic(IP) Local for OpenCCU connection."""
    sender_channel_address = service.data[CONF_SENDER_CHANNEL_ADDRESS]
    receiver_channel_address = service.data[CONF_RECEIVER_CHANNEL_ADDRESS]

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        try:
            await hm_device.client.remove_link(
                sender_address=sender_channel_address,
                receiver_address=receiver_channel_address,
            )
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
        _LOGGER.debug("Called remove_link")


async def _async_service_export_device_definition(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to call setValue method for Homematic(IP) Local for OpenCCU devices."""
    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        try:
            await hm_device.export_device_definition()
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc

        _LOGGER.debug(
            "Called export_device_definition: %s, %s",
            hm_device.name,
            hm_device.address,
        )


async def _async_service_reload_device_config(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to reload device configuration for a Homematic(IP) Local for OpenCCU device."""
    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        await _async_check_device(hass=hass, service=service, hm_device=hm_device, scope=SCOPE_SCHEDULE_EDIT)
        try:
            await hm_device.reload_device_config()
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc

        _LOGGER.debug(
            "Called reload_device_config: %s, %s",
            hm_device.name,
            hm_device.address,
        )


async def _async_service_reload_channel_config(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to reload channel configuration for a Homematic(IP) Local for OpenCCU device."""
    channel_no = service.data.get(CONF_CHANNEL)

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        channel_address = f"{hm_device.address}:{channel_no}" if channel_no is not None else hm_device.address
        try:
            if channel := hm_device.channels.get(channel_address):
                await channel.reload_channel_config()
            else:
                raise HomeAssistantError(f"Channel {channel_no} not found on device {hm_device.address}")
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc

        _LOGGER.debug(
            "Called reload_channel_config: %s, %s:%d",
            hm_device.name,
            hm_device.address,
            channel_no,
        )


async def _async_service_force_device_availability(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to force device availability on a Homematic(IP) Local for OpenCCU devices."""
    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        hm_device.set_forced_availability(forced_availability=ForcedDeviceAvailability.FORCE_TRUE)
        _LOGGER.debug(
            "Called force_device_availability: %s, %s",
            hm_device.name,
            hm_device.address,
        )


async def _async_service_get_device_value(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Service to call getValue method for Homematic(IP) Local for OpenCCU devices."""
    channel_no = service.data[CONF_CHANNEL]
    parameter = service.data[CONF_PARAMETER]

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        await _async_check_device(hass=hass, service=service, hm_device=hm_device, policy=POLICY_READ)
        try:
            if (
                value := await hm_device.client.get_value(
                    channel_address=f"{hm_device.address}:{channel_no}",
                    paramset_key=ParamsetKey.VALUES,
                    parameter=parameter,
                    convert_from_pd=True,
                )
            ) is not None:
                return {"result": value}
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
    return None


async def _async_service_get_link_peers(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Service to call the getLinkPeers method on a Homematic(IP) Local for OpenCCU connection."""
    channel_no = service.data.get(CONF_CHANNEL)

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        await _async_check_device(hass=hass, service=service, hm_device=hm_device, policy=POLICY_READ)
        address = f"{hm_device.address}:{channel_no}" if channel_no is not None else hm_device.address
        try:
            return cast(ServiceResponse, {address: await hm_device.client.get_link_peers(channel_address=address)})
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
    return None


async def _async_service_get_link_paramset(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Service to call the getParamset method for links on a Homematic(IP) Local for OpenCCU connection."""
    sender_channel_address = service.data[CONF_SENDER_CHANNEL_ADDRESS]
    receiver_channel_address = service.data[CONF_RECEIVER_CHANNEL_ADDRESS]

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        await _async_check_device(hass=hass, service=service, hm_device=hm_device, policy=POLICY_READ)
        try:
            return dict(
                await hm_device.client.get_paramset(
                    channel_address=receiver_channel_address,
                    paramset_key=sender_channel_address,
                    convert_from_pd=True,
                )
            )
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
    return None


async def _async_service_get_paramset(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Service to call the getParamset method on a Homematic(IP) Local for OpenCCU connection."""
    channel_no = service.data.get(CONF_CHANNEL)
    paramset_key = ParamsetKey(service.data[CONF_PARAMSET_KEY])

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        await _async_check_device(
            hass=hass,
            service=service,
            hm_device=hm_device,
            scope=SCOPE_DEVICE_CONFIG if paramset_key == ParamsetKey.MASTER else None,
            policy=POLICY_READ,
        )
        address = f"{hm_device.address}:{channel_no}" if channel_no is not None else hm_device.address
        try:
            return dict(
                await hm_device.client.get_paramset(
                    channel_address=address,
                    paramset_key=paramset_key,
                    convert_from_pd=True,
                )
            )
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
    return None


async def _async_service_get_variable_value(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Service to call read value from Homematic(IP) Local for OpenCCU system variable."""
    entry_id = service.data[CONF_ENTRY_ID]
    name = service.data[CONF_NAME]

    if control := _async_get_control_unit(hass=hass, entry_id=entry_id):
        _raise_if_variable_unknown(control=control, name=name)
        try:
            value: Any = control.central.hub_coordinator.get_system_variable(legacy_name=name)
            # aiohomematic asks the CCU, the openccu-loom client answers from its store.
            if isawaitable(value):
                value = await value
            if value is not None:
                return {"result": value}
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
    return None


async def _async_service_set_device_value(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to call setValue method for Homematic(IP) Local for OpenCCU devices."""
    channel_no = service.data[CONF_CHANNEL]
    parameter = service.data[CONF_PARAMETER]
    value = service.data[CONF_VALUE]
    value_type = service.data.get(CONF_VALUE_TYPE)
    wait_for_callback = service.data.get(CONF_WAIT_FOR_CALLBACK)
    rx_mode = service.data.get(CONF_RX_MODE)
    if value_type:
        # Convert value into correct XML-RPC Type.
        # https://docs.python.org/3/library/xmlrpc.client.html#xmlrpc.client.ServerProxy
        if value_type == "int":
            value = int(value)
        elif value_type == "double":
            value = float(value)
        elif value_type == "boolean":
            value = to_bool(value=value)
        elif value_type == "dateTime.iso8601":
            value = datetime.strptime(value, "%Y%m%dT%H:%M:%S")
        else:
            # Default is 'string'
            value = str(value)

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        await _async_check_device(
            hass=hass,
            service=service,
            hm_device=hm_device,
            scope=SCOPE_DEVICE_CONFIG if is_configuration_value(parameter=parameter, value=value) else None,
        )
        channel_address = f"{hm_device.address}:{channel_no}"
        retry = _get_retry(
            service=service, hm_device=hm_device, channel_address=channel_address, values={parameter: value}
        )
        try:
            result = await hm_device.client.set_value(
                channel_address=channel_address,
                paramset_key=ParamsetKey.VALUES,
                parameter=parameter,
                value=value,
                wait_for_callback=wait_for_callback,
                rx_mode=rx_mode,
                check_against_pd=True,
                retry=retry,
            )
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
        _raise_if_replaced(hm_device=hm_device, channel_address=channel_address, parameters=(parameter,), result=result)


async def _async_service_set_variable_value(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to call setValue method for Homematic(IP) Local for OpenCCU system variable."""
    entry_id = service.data[CONF_ENTRY_ID]
    name = service.data[CONF_NAME]
    value = service.data[CONF_VALUE]

    if control := _async_get_control_unit(hass=hass, entry_id=entry_id):
        _raise_if_variable_unknown(control=control, name=name)
        try:
            await control.central.hub_coordinator.set_system_variable(legacy_name=name, value=value)
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc


async def _async_service_clear_cache(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to clear the cache."""
    entry_id = service.data[CONF_ENTRY_ID]
    if control := _async_get_control_unit(hass=hass, entry_id=entry_id):
        try:
            await control.central.cache_coordinator.clear_all()
        except loom_forbidden_error() as err:
            raise HomeAssistantError(f"clear_cache: {LOOM_ADMIN_ROLE_HINT}") from err
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc


async def _async_service_confirm_all_delayed_devices(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to confirm all delayed devices at once."""
    from homeassistant.helpers.issue_registry import async_delete_issue  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

    from .repairs import REPAIR_CALLBACKS, async_get_delayed_issue_ids  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

    entry_id = service.data[CONF_ENTRY_ID]
    if not _async_get_control_unit(hass=hass, entry_id=entry_id):
        return

    delayed_issue_ids = async_get_delayed_issue_ids(hass=hass, entry_id=entry_id)

    for issue_id in delayed_issue_ids:
        # Execute the fix callback with empty device name
        if cb := REPAIR_CALLBACKS.pop(issue_id, None):
            try:
                await cb(device_name="")
            except Exception:
                _LOGGER.exception("Failed to confirm delayed device for issue %s", issue_id)

        # Delete the repair issue
        async_delete_issue(hass=hass, domain=DOMAIN, issue_id=issue_id)

    _LOGGER.info("Confirmed %d delayed devices", len(delayed_issue_ids))


async def _async_service_fetch_system_variables(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to fetch system variables from backend."""
    entry_id = service.data[CONF_ENTRY_ID]
    if control := _async_get_control_unit(hass=hass, entry_id=entry_id):
        try:
            await control.central.hub_coordinator.fetch_program_data(scheduled=False)
            await control.central.hub_coordinator.fetch_sysvar_data(scheduled=False)
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc


async def _async_service_put_link_paramset(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to call the putParamset method for link manipulation on a Homematic(IP) Local for OpenCCU connection."""
    sender_channel_address = service.data[CONF_SENDER_CHANNEL_ADDRESS]
    receiver_channel_address = service.data[CONF_RECEIVER_CHANNEL_ADDRESS]
    # When passing in the paramset from a YAML file we get an OrderedDict
    # here instead of a dict, so add this explicit cast.
    # The service schema makes sure that this cast works.
    values = dict(service.data[CONF_PARAMSET])
    rx_mode = service.data.get(CONF_RX_MODE)
    retry: bool = service.data.get(CONF_RETRY, True)

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        try:
            await hm_device.client.put_paramset(
                channel_address=receiver_channel_address,
                paramset_key_or_link_address=sender_channel_address,
                values=values,
                rx_mode=rx_mode,
                check_against_pd=True,
                retry=retry,
            )
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc


async def _async_service_put_paramset(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to call the putParamset method on a Homematic(IP) Local for OpenCCU connection."""
    channel_no = service.data.get(CONF_CHANNEL)
    paramset_key = ParamsetKey(service.data[CONF_PARAMSET_KEY])
    # When passing in the paramset from a YAML file we get an OrderedDict
    # here instead of a dict, so add this explicit cast.
    # The service schema makes sure that this cast works.
    values = dict(service.data[CONF_PARAMSET])
    wait_for_callback = service.data.get(CONF_WAIT_FOR_CALLBACK)
    rx_mode = service.data.get(CONF_RX_MODE)

    if hm_device := _async_get_hm_device_by_service_data(hass=hass, service=service):
        await _async_check_device(
            hass=hass,
            service=service,
            hm_device=hm_device,
            scope=SCOPE_DEVICE_CONFIG
            if paramset_key == ParamsetKey.MASTER or is_configuration_paramset(values=values)
            else None,
        )
        channel_address = f"{hm_device.address}:{channel_no}" if channel_no is not None else hm_device.address
        retry = _get_retry(
            service=service,
            hm_device=hm_device,
            channel_address=channel_address,
            values=values if paramset_key == ParamsetKey.VALUES else {},
        )
        try:
            result = await hm_device.client.put_paramset(
                channel_address=channel_address,
                paramset_key_or_link_address=paramset_key,
                values=values,
                wait_for_callback=wait_for_callback,
                rx_mode=rx_mode,
                check_against_pd=True,
                retry=retry,
            )
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
        if paramset_key == ParamsetKey.VALUES:
            _raise_if_replaced(
                hm_device=hm_device,
                channel_address=channel_address,
                parameters=tuple(str(name) for name in values),
                result=result,
            )


async def _async_service_record_session(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to clear the cache."""
    entry_id = service.data[CONF_ENTRY_ID]
    on_time = service.data[CONF_ON_TIME]
    randomize_output = service.data[CONF_RANDOMIZE_OUTPUT]

    if control := _async_get_control_unit(hass=hass, entry_id=entry_id):
        try:
            await control.central.cache_coordinator.recorder.activate(
                on_time=on_time, auto_save=True, randomize_output=randomize_output, use_ts_in_file_name=True
            )
        except loom_forbidden_error() as err:
            raise HomeAssistantError(f"record_session: {LOOM_ADMIN_ROLE_HINT}") from err
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc


async def _async_service_update_device_firmware_data(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Service to clear the cache."""
    entry_id = service.data[CONF_ENTRY_ID]
    if control := _async_get_control_unit(hass=hass, entry_id=entry_id):
        try:
            await control.central.device_coordinator.refresh_firmware_data()
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc


async def _async_service_create_ccu_backup(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Service to create and download a backup from the CCU and save to file."""
    entry_id = service.data[CONF_ENTRY_ID]

    if control := _async_get_control_unit(hass=hass, entry_id=entry_id):
        # Only some systems can produce a backup at all; refuse the others
        # instead of letting the central fail on a request it cannot serve.
        if not control.central.system_information.has_backup:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="backup_not_supported",
                translation_placeholders={"name": control.central.name},
            )
        try:
            backup_data = await control.central.create_backup_and_download()
            if backup_data is None:
                raise HomeAssistantError("Failed to create and download backup from CCU")
            backup_path = await async_save_backup(
                hass=hass, directory=control.backup_directory, backup_data=backup_data
            )

            _LOGGER.info("CCU backup saved to %s (%d bytes)", backup_path, len(backup_data.content))

            return {
                "success": True,
                "path": str(backup_path),
                "filename": backup_path.name,
                "size": len(backup_data.content),
            }
        except loom_forbidden_error() as err:
            raise HomeAssistantError(f"create_ccu_backup: {LOOM_ADMIN_ROLE_HINT}") from err
        except BaseHomematicException as bhexc:
            raise HomeAssistantError(bhexc) from bhexc
    return None


@callback
def _async_get_control_unit(*, hass: HomeAssistant, entry_id: str) -> ControlUnit | None:
    """Get ControlUnit by entry_id."""
    entry: HomematicConfigEntry | None = hass.config_entries.async_get_entry(entry_id=entry_id)
    if entry and entry.domain == DOMAIN:
        if entry.state != ConfigEntryState.LOADED:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="entry_not_loaded",
                translation_placeholders={"name": entry.title},
            )
        return entry.runtime_data

    _LOGGER.warning("Config entry %s is deactivated or not available", entry_id)
    return None


@callback
def _async_get_hm_device_by_service_data(*, hass: HomeAssistant, service: ServiceCall) -> DeviceProtocol:
    """Service to force device availability on a Homematic(IP) Local for OpenCCU devices."""
    hm_device: DeviceProtocol | None = None
    message = "No device found"

    if device_id := service.data.get(CONF_DEVICE_ID):
        hm_device = _asnyc_get_hm_device_by_id(hass=hass, device_id=device_id)
        if not hm_device:
            message = f"No device found by device_id {device_id} for service {service.domain}.{service.service}"
    elif device_address := service.data.get(CONF_DEVICE_ADDRESS):
        hm_device = _async_get_hm_device_by_address(hass=hass, device_address=device_address)
        if not hm_device:
            message = (
                f"No device found by device_address {device_address} for service {service.domain}.{service.service}"
            )
    elif channel_address := service.data.get(CONF_CHANNEL_ADDRESS):
        hm_device = _async_get_hm_device_by_address(
            hass=hass, device_address=get_device_address(address=channel_address)
        )
        if not hm_device:
            message = (
                f"No device found by channel_address {channel_address} for service {service.domain}.{service.service}"
            )
    elif receiver_channel_address := service.data.get(CONF_RECEIVER_CHANNEL_ADDRESS):
        hm_device = _async_get_hm_device_by_address(
            hass=hass, device_address=get_device_address(address=receiver_channel_address)
        )
        if not hm_device:
            message = f"No device found by receiver_channel_address {receiver_channel_address} for service {service.domain}.{service.service}"
    if not hm_device:
        _LOGGER.warning(message)
        raise HomeAssistantError(message)
    return hm_device


@callback
def _async_get_entry_id_for_device(*, hass: HomeAssistant, hm_device: DeviceProtocol) -> str | None:
    """Return the config entry_id that owns the given device."""
    for control_unit in _async_get_control_units(hass=hass):
        if control_unit.central.device_coordinator.get_device(address=hm_device.address) is hm_device:
            return control_unit.entry_id
    return None


async def _async_check_device(
    *,
    hass: HomeAssistant,
    service: ServiceCall,
    hm_device: DeviceProtocol,
    scope: str | None = None,
    policy: str = POLICY_CONTROL,
) -> None:
    """Check that the caller may use this device, and holds the permission scope if one is given."""
    if (user_id := service.context.user_id) is None:
        return
    entry_id = _async_get_entry_id_for_device(hass=hass, hm_device=hm_device)
    if scope is not None:
        await check_service_permission(hass=hass, entry_id=entry_id, user_id=user_id, required_scope=scope)
    await async_check_device_access(
        hass=hass, entry_id=entry_id, device_address=hm_device.address, user_id=user_id, policy=policy
    )


@callback
def _get_retry(
    *, service: ServiceCall, hm_device: DeviceProtocol, channel_address: str, values: dict[Any, Any]
) -> bool:
    """Return whether a command may be repeated: one that opens or triggers something only if the caller asks for it."""
    if (retry := service.data.get(CONF_RETRY)) is not None:
        return bool(retry)
    channel = hm_device.channels.get(channel_address)
    channel_type = channel.type_name if channel else None
    return not any(
        is_one_time_command(parameter=str(name), value=value, channel_type=channel_type)
        for name, value in values.items()
    )


@callback
def _raise_if_replaced(
    *, hm_device: DeviceProtocol, channel_address: str, parameters: tuple[str, ...], result: Any
) -> None:
    """
    Raise when a newer command took the place of one for a lock or a garage door.

    The client reports this with an empty set. The openccu-loom client returns nothing
    at all, which says neither.
    """
    if result is None or result:
        return
    channel = hm_device.channels.get(channel_address)
    channel_type = channel.type_name if channel else None
    if any(is_lock_or_door_command(parameter=parameter, channel_type=channel_type) for parameter in parameters):
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="command_replaced",
            translation_placeholders={"name": hm_device.name or hm_device.address},
        )


@callback
def _raise_if_variable_unknown(*, control: ControlUnit, name: str) -> None:
    """Raise when Home Assistant does not know this system variable of the CCU."""
    for data_point in control.central.hub_coordinator.get_hub_data_points():
        # Only a system variable has a ``vid``; a program may carry the same name.
        if hasattr(data_point, "vid") and data_point.legacy_name == name:
            return
    raise HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key="unknown_system_variable",
        translation_placeholders={"variable": name, "name": control.central.name},
    )


@callback
def async_get_config_entries(*, hass: HomeAssistant) -> list[HomematicConfigEntry]:
    """Get config entries for HomematicIP local."""
    return hass.config_entries.async_entries(domain=DOMAIN, include_ignore=False, include_disabled=False)


@callback
def async_get_loaded_config_entries(*, hass: HomeAssistant) -> list[HomematicConfigEntry]:
    """Get config entries for HomematicIP local."""
    return [
        entry
        for entry in hass.config_entries.async_entries(domain=DOMAIN, include_ignore=False, include_disabled=False)
        if entry.state == ConfigEntryState.LOADED
    ]


@callback
def _async_get_control_units(*, hass: HomeAssistant) -> list[ControlUnit]:
    """Get control units of the loaded config entries for HomematicIP local."""
    return [entry.runtime_data for entry in async_get_loaded_config_entries(hass=hass)]


@callback
def _async_get_hm_device_by_address(*, hass: HomeAssistant, device_address: str) -> DeviceProtocol | None:
    """Return the Homematic device."""
    for control_unit in _async_get_control_units(hass=hass):
        if hm_device := control_unit.central.device_coordinator.get_device(address=device_address):
            return hm_device
    return None


@callback
def _async_get_cu_by_interface_id(*, hass: HomeAssistant, interface_id: str) -> ControlUnit | None:
    """Get ControlUnit by interface_id."""
    for control_unit in _async_get_control_units(hass=hass):
        if control_unit.central.client_coordinator.has_client(interface_id=interface_id):
            return control_unit
    return None


@callback
def _asnyc_get_hm_device_by_id(*, hass: HomeAssistant, device_id: str) -> DeviceProtocol | None:
    """Return the Homematic device."""
    # No annotation: HA returns a main or a child device entry here, and the
    # union type naming that is younger than the supported HA range.
    device_entry = dr.async_get(hass).async_get(device_id)
    if not device_entry:
        return None
    if (device_address := get_device_address_from_identifiers(identifiers=device_entry.identifiers)) is None:
        return None
    # Two entries can hold a device with the same address, so the registry entry decides.
    for entry in async_get_loaded_config_entries(hass=hass):
        if entry.entry_id == device_entry.config_entry_id:
            return entry.runtime_data.central.device_coordinator.get_device(address=device_address)
    return None


async def _async_service_get_schedule(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Handle get_schedule service call."""
    hm_device = _async_get_hm_device_by_service_data(hass=hass, service=service)
    await _async_check_device(hass=hass, service=service, hm_device=hm_device, policy=POLICY_READ)
    wp_dp = hm_device.week_profile_data_point
    if wp_dp is None:
        raise HomeAssistantError(f"Device {hm_device.name} does not support schedules")
    try:
        return cast(ServiceResponse, await wp_dp.get_schedule(force_load=True))
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
    except ValidationError as vexc:
        errors = "; ".join(e["msg"] for e in vexc.errors())
        raise HomeAssistantError(f"Invalid schedule data: {errors}") from vexc


async def _async_service_set_schedule(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Handle set_schedule service call."""
    hm_device = _async_get_hm_device_by_service_data(hass=hass, service=service)
    await _async_check_device(hass=hass, service=service, hm_device=hm_device, scope=SCOPE_SCHEDULE_EDIT)
    wp_dp = hm_device.week_profile_data_point
    if wp_dp is None:
        raise HomeAssistantError(f"Device {hm_device.name} does not support schedules")
    try:
        await wp_dp.set_schedule(schedule_data=service.data[ATTR_SCHEDULE_DATA])
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
    except ValidationError as vexc:
        errors = "; ".join(e["msg"] for e in vexc.errors())
        raise HomeAssistantError(f"Invalid schedule data: {errors}") from vexc


async def _async_service_get_schedule_profile(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Handle get_schedule_profile service call."""
    hm_device = _async_get_hm_device_by_service_data(hass=hass, service=service)
    await _async_check_device(hass=hass, service=service, hm_device=hm_device, policy=POLICY_READ)
    wp_dp = hm_device.climate_week_profile_data_point
    if wp_dp is None:
        raise HomeAssistantError(f"Device {hm_device.name} does not support climate schedules")
    profile = ScheduleProfile(service.data[ATTR_PROFILE])
    try:
        return cast(ServiceResponse, await wp_dp.get_schedule_profile(profile=profile, force_load=True))
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
    except ValidationError as vexc:
        errors = "; ".join(e["msg"] for e in vexc.errors())
        raise HomeAssistantError(f"Invalid schedule data: {errors}") from vexc


async def _async_service_get_schedule_weekday(*, hass: HomeAssistant, service: ServiceCall) -> ServiceResponse:
    """Handle get_schedule_weekday service call."""
    hm_device = _async_get_hm_device_by_service_data(hass=hass, service=service)
    await _async_check_device(hass=hass, service=service, hm_device=hm_device, policy=POLICY_READ)
    wp_dp = hm_device.climate_week_profile_data_point
    if wp_dp is None:
        raise HomeAssistantError(f"Device {hm_device.name} does not support climate schedules")
    profile = ScheduleProfile(service.data[ATTR_PROFILE])
    weekday = WeekdayStr(service.data[ATTR_WEEKDAY])
    try:
        return cast(
            ServiceResponse,
            await wp_dp.get_schedule_weekday(profile=profile, weekday=weekday, force_load=True),
        )
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
    except ValidationError as vexc:
        errors = "; ".join(e["msg"] for e in vexc.errors())
        raise HomeAssistantError(f"Invalid schedule data: {errors}") from vexc


async def _async_service_set_schedule_profile(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Handle set_schedule_profile service call."""
    hm_device = _async_get_hm_device_by_service_data(hass=hass, service=service)
    await _async_check_device(hass=hass, service=service, hm_device=hm_device, scope=SCOPE_SCHEDULE_EDIT)
    wp_dp = hm_device.climate_week_profile_data_point
    if wp_dp is None:
        raise HomeAssistantError(f"Device {hm_device.name} does not support climate schedules")
    profile = ScheduleProfile(service.data[ATTR_PROFILE])
    profile_data = service.data[ATTR_SIMPLE_PROFILE_DATA]
    try:
        await wp_dp.set_schedule_profile(profile=profile, profile_data=profile_data)
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
    except ValidationError as vexc:
        errors = "; ".join(e["msg"] for e in vexc.errors())
        raise HomeAssistantError(f"Invalid schedule data: {errors}") from vexc


async def _async_service_set_schedule_weekday(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Handle set_schedule_weekday service call."""
    hm_device = _async_get_hm_device_by_service_data(hass=hass, service=service)
    await _async_check_device(hass=hass, service=service, hm_device=hm_device, scope=SCOPE_SCHEDULE_EDIT)
    wp_dp = hm_device.climate_week_profile_data_point
    if wp_dp is None:
        raise HomeAssistantError(f"Device {hm_device.name} does not support climate schedules")
    profile = ScheduleProfile(service.data[ATTR_PROFILE])
    weekday = WeekdayStr(service.data[ATTR_WEEKDAY])
    base_temperature = float(service.data[ATTR_BASE_TEMPERATURE])
    simple_weekday_list = service.data[ATTR_SIMPLE_WEEKDAY_LIST]
    try:
        weekday_data = ClimateWeekdaySchedule(
            base_temperature=base_temperature,
            periods=simple_weekday_list,
        )
        await wp_dp.set_schedule_weekday(
            profile=profile,
            weekday=weekday,
            weekday_data=weekday_data.model_dump(),
        )
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
    except ValidationError as vexc:
        errors = "; ".join(e["msg"] for e in vexc.errors())
        raise HomeAssistantError(f"Invalid schedule data: {errors}") from vexc


async def _async_service_copy_schedule(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Handle copy_schedule service call."""
    source_device = _async_get_hm_device_by_service_data(hass=hass, service=service)
    await _async_check_device(hass=hass, service=service, hm_device=source_device, scope=SCOPE_SCHEDULE_EDIT)
    source_dp = source_device.climate_week_profile_data_point
    if source_dp is None:
        raise HomeAssistantError(f"Device {source_device.name} does not support climate schedules")
    target_device_id = service.data[ATTR_TARGET_DEVICE_ID]
    target_device = _asnyc_get_hm_device_by_id(hass=hass, device_id=target_device_id)
    if target_device is None:
        raise HomeAssistantError(f"Target device {target_device_id} not found")
    await _async_check_device(hass=hass, service=service, hm_device=target_device, scope=SCOPE_SCHEDULE_EDIT)
    target_dp = target_device.climate_week_profile_data_point
    if target_dp is None:
        raise HomeAssistantError(f"Target device {target_device.name} does not support climate schedules")
    try:
        await source_dp.copy_schedule(target_data_point=target_dp)
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc


async def _async_service_copy_schedule_profile(*, hass: HomeAssistant, service: ServiceCall) -> None:
    """Handle copy_schedule_profile service call."""
    device = _async_get_hm_device_by_service_data(hass=hass, service=service)
    await _async_check_device(hass=hass, service=service, hm_device=device, scope=SCOPE_SCHEDULE_EDIT)
    dp = device.climate_week_profile_data_point
    if dp is None:
        raise HomeAssistantError(f"Device {device.name} does not support climate schedules")
    source_profile = ScheduleProfile(service.data[ATTR_SOURCE_PROFILE])
    target_profile = ScheduleProfile(service.data[ATTR_TARGET_PROFILE])
    target_dp: ClimateWeekProfileDataPointProtocol | None = None
    if target_device_id := service.data.get(ATTR_TARGET_DEVICE_ID):
        target_device = _asnyc_get_hm_device_by_id(hass=hass, device_id=target_device_id)
        if target_device is None:
            raise HomeAssistantError(f"Target device {target_device_id} not found")
        await _async_check_device(hass=hass, service=service, hm_device=target_device, scope=SCOPE_SCHEDULE_EDIT)
        target_dp = target_device.climate_week_profile_data_point
        if target_dp is None:
            raise HomeAssistantError(f"Target device {target_device.name} does not support climate schedules")
    try:
        await dp.copy_schedule_profile(
            source_profile=source_profile,
            target_profile=target_profile,
            target_data_point=target_dp,
        )
    except BaseHomematicException as bhexc:
        raise HomeAssistantError(bhexc) from bhexc
