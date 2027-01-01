"""Homematic(IP) Local for OpenCCU is a Python 3 module for Home Assistant and Homematic(IP) devices."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from datetime import datetime
import logging
from typing import Any, Final

from aiohomematic.central import CentralUnit
from aiohomematic.const import SYSVAR_STATE_PATH_ROOT
from homeassistant.components.mqtt.models import ReceiveMessage
from homeassistant.components.mqtt.subscription import (
    EntitySubscription,
    async_prepare_subscribe_topics,
    async_subscribe_topics,
    async_unsubscribe_topics,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.util.json import json_loads_object

from .const import (
    BACKEND_LOOM,
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_ENABLE_MQTT,
    CONF_MQTT_PREFIX,
    DEFAULT_ENABLE_MQTT,
    DEFAULT_MQTT_PREFIX,
    DOMAIN,
)
from .support import plain_text

_LOGGER = logging.getLogger(__name__)

_PREFIX_ISSUE_KEY: Final = "mqtt_prefix_shared"
# Assumption: the value of one parameter or system variable stays far below this.
_MAX_PAYLOAD_LENGTH: Final = 64 * 1024


def _mqtt_prefix(*, data: Mapping[str, Any]) -> str | None:
    """Return the MQTT prefix a direct-CCU entry listens on, or None when it does not use MQTT."""
    advanced_config = data.get(CONF_ADVANCED_CONFIG, {})
    if data.get(CONF_BACKEND) == BACKEND_LOOM or not advanced_config.get(CONF_ENABLE_MQTT, DEFAULT_ENABLE_MQTT):
        return None
    return str(advanced_config.get(CONF_MQTT_PREFIX, DEFAULT_MQTT_PREFIX))


@callback
def async_get_mqtt_prefix_rival(
    *, hass: HomeAssistant, entry_id: str | None, data: Mapping[str, Any]
) -> ConfigEntry | None:
    """
    Return another entry that listens on the MQTT prefix of ``data``, or None.

    The topics do not name the CCU, so with one prefix a value of one CCU would
    also be taken for the same address of the other.
    """
    if (prefix := _mqtt_prefix(data=data)) is None:
        return None
    return next(
        (
            entry
            for entry in hass.config_entries.async_entries(DOMAIN, include_ignore=False, include_disabled=False)
            if entry.entry_id != entry_id and _mqtt_prefix(data=entry.data) == prefix
        ),
        None,
    )


@callback
def async_update_mqtt_prefix_issues(*, hass: HomeAssistant) -> None:
    """Keep one repair issue for every entry that shares its MQTT prefix with another entry."""
    for entry in hass.config_entries.async_entries(DOMAIN, include_ignore=False):
        issue_id = f"{entry.entry_id}_{_PREFIX_ISSUE_KEY}"
        rival = (
            None
            if entry.disabled_by
            else async_get_mqtt_prefix_rival(hass=hass, entry_id=entry.entry_id, data=entry.data)
        )
        if rival is None:
            ir.async_delete_issue(hass=hass, domain=DOMAIN, issue_id=issue_id)
            continue
        ir.async_create_issue(
            hass=hass,
            domain=DOMAIN,
            config_entry_id=entry.entry_id,
            issue_id=issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=_PREFIX_ISSUE_KEY,
            translation_placeholders={
                "instance_name": plain_text(text=entry.title),
                "other": plain_text(text=rival.title),
            },
        )


def _payload_value(*, msg: ReceiveMessage) -> Any | None:
    """Return the value a message carries, or None when it carries none that can be read."""
    if len(msg.payload) > _MAX_PAYLOAD_LENGTH:
        _LOGGER.debug("Ignoring MQTT message on %s: %s characters", msg.topic, len(msg.payload))
        return None
    try:
        return json_loads_object(msg.payload).get("v")
    except ValueError as err:
        _LOGGER.debug("Ignoring MQTT message on %s: %s", msg.topic, err)
        return None


class MQTTConsumer:
    """The mqtt consumer."""

    def __init__(self, hass: HomeAssistant, central: CentralUnit, mqtt_prefix: str) -> None:
        """Init the mqtt consumer."""
        self._hass: Final = hass
        self._central: Final = central
        self._mqtt_prefix: Final = f"{mqtt_prefix}/" if mqtt_prefix else ""
        self._sub_state: dict[str, EntitySubscription] | None = None
        self._lock: Final = asyncio.Lock()
        self._closed = False

    async def subscribe(self) -> bool:
        """
        Subscribe to the topics of the devices the central has now, and return False without MQTT.

        Called again whenever devices may have been added: a topic that is
        already subscribed is kept, one whose device is gone is given up.
        """
        async with self._lock:
            if self._closed:
                return True
            if not self._mqtt_is_configured():
                return False
            self._sub_state = async_prepare_subscribe_topics(self._hass, self._sub_state, self._get_topics())
            await async_subscribe_topics(self._hass, self._sub_state)
            return True

    def unsubscribe(self) -> None:
        """Unsubscribe from events for good."""
        self._closed = True
        if not self._mqtt_is_configured():
            return
        if self._sub_state:
            async_unsubscribe_topics(self._hass, self._sub_state)

    def _get_topics(self) -> dict[str, dict[str, Any]]:
        """Return the topics for the central."""
        topics: dict[str, dict[str, Any]] = {}
        for state_path in self._central.query_facade.get_state_paths(rpc_callback_supported=False):
            topics[state_path.replace("/", "_")] = {
                "topic": f"{self._mqtt_prefix}{state_path}",
                "msg_callback": lambda msg: self._on_device_mqtt_msg_receive(msg=msg),
                "qos": 0,
            }
        topics["sysvar_topics"] = {
            "topic": f"{self._mqtt_prefix}{SYSVAR_STATE_PATH_ROOT}/+",
            "msg_callback": lambda msg: self._on_sysvar_mqtt_msg_receive(msg=msg),
            "qos": 0,
        }

        return topics

    def _mqtt_is_configured(self) -> bool:
        """Check if mqtt is configured."""
        return self._hass.data.get("mqtt") is not None

    @callback
    def _on_device_mqtt_msg_receive(self, msg: ReceiveMessage) -> None:
        """Do something on message receive."""
        payload_value = _payload_value(msg=msg)
        _LOGGER.debug("Device MQTT Message received: %s", payload_value)
        state_path = msg.topic.removeprefix(self._mqtt_prefix)
        if (
            payload_value is not None
            and (dp := self._central.query_facade.get_generic_data_point(state_path=state_path))
            and not dp.device.client.capabilities.rpc_callback
        ):
            self._hass.create_task(
                target=dp.event(value=payload_value, received_at=datetime.now()),
                name="hmip_mqtt_event",
            )

    @callback
    def _on_sysvar_mqtt_msg_receive(self, msg: ReceiveMessage) -> None:
        """Do something on message receive."""
        payload_value = _payload_value(msg=msg)
        _LOGGER.debug("Sysvar MQTT Message received: %s", payload_value)
        state_path = msg.topic.removeprefix(self._mqtt_prefix)
        if payload_value is not None and (
            sv := self._central.hub_coordinator.get_sysvar_data_point(state_path=state_path)
        ):
            self._hass.create_task(
                target=sv.event(value=payload_value, received_at=datetime.now()),
                name="hmip_mqtt_event",
            )
