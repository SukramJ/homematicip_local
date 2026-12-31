"""Provides device actions for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

from typing import Any

import probatio as vol

from aiohomematic.const import Parameter
from aiohomematic.exceptions import BaseHomematicException
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_DEVICE_ID, CONF_DOMAIN, CONF_TYPE
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.typing import ConfigType, TemplateVarsType

from .backend_types import DP_ACTION_OR_BUTTON
from .const import CONF_SUBTYPE, DOMAIN
from .control_unit import ControlUnit
from .support import get_device_address_from_identifiers

ACTION_PARAMS = {Parameter.PRESS_LONG, Parameter.PRESS_SHORT}
ACTION_TYPES = {param.lower() for param in ACTION_PARAMS}

ACTION_SCHEMA = cv.DEVICE_ACTION_BASE_SCHEMA.extend(
    {
        vol.Required(CONF_TYPE): vol.In(ACTION_TYPES),
        vol.Required(CONF_SUBTYPE): int,
    }
)


async def async_get_actions(hass: HomeAssistant, device_id: str) -> list[dict[str, Any]]:
    """List device actions for Homematic(IP) Local for OpenCCU devices."""

    device_registry = dr.async_get(hass)
    if (device := device_registry.async_get(device_id)) is None:
        return []
    if (device_address := get_device_address_from_identifiers(identifiers=device.identifiers)) is None:
        return []

    actions = []
    if (
        (entry := hass.config_entries.async_get_entry(entry_id=device.config_entry_id))
        and entry.domain == DOMAIN
        and entry.state is ConfigEntryState.LOADED
    ):
        control_unit: ControlUnit = entry.runtime_data
        if hm_device := control_unit.central.device_coordinator.get_device(address=device_address):
            for dp in hm_device.generic_data_points:
                if not isinstance(dp, DP_ACTION_OR_BUTTON):
                    continue
                if dp.parameter not in ACTION_PARAMS:
                    continue

                action = {
                    CONF_DOMAIN: DOMAIN,
                    CONF_DEVICE_ID: device_id,
                    CONF_TYPE: dp.parameter.lower(),
                    CONF_SUBTYPE: dp.channel.no,
                }
                actions.append(action)

    return actions


async def async_call_action_from_config(
    hass: HomeAssistant,
    config: ConfigType,
    variables: TemplateVarsType,
    context: Context | None,
) -> None:
    """Execute a device action."""
    device_id: str = config[CONF_DEVICE_ID]
    action_type: str = config[CONF_TYPE]
    action_subtype: int = config[CONF_SUBTYPE]

    device_registry = dr.async_get(hass)
    if (device := device_registry.async_get(device_id)) is None:
        return
    if (device_address := get_device_address_from_identifiers(identifiers=device.identifiers)) is None:
        return

    if (entry := hass.config_entries.async_get_entry(entry_id=device.config_entry_id)) and entry.domain == DOMAIN:
        if entry.state is not ConfigEntryState.LOADED:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="entry_not_loaded",
                translation_placeholders={"name": entry.title},
            )
        control_unit: ControlUnit = entry.runtime_data
        if hm_device := control_unit.central.device_coordinator.get_device(address=device_address):
            for dp in hm_device.generic_data_points:
                if not isinstance(dp, DP_ACTION_OR_BUTTON):
                    continue
                if dp.parameter == action_type.upper() and dp.channel.no == action_subtype:
                    try:
                        await dp.send_value(value=True)
                    except BaseHomematicException as err:
                        raise HomeAssistantError(str(err)) from err
