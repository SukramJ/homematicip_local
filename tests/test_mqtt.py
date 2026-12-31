"""
Unit tests for custom_components.homematicip_local.mqtt.

Covers:
- Subscribe/unsubscribe logic depending on MQTT availability in hass.data.
- Message handlers for device and sysvar topics invoking central callbacks with parsed values.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.homematicip_local.const import (
    BACKEND_LOOM,
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_ENABLE_MQTT,
    CONF_MQTT_PREFIX,
    DOMAIN,
)
from custom_components.homematicip_local.mqtt import MQTTConsumer, async_update_mqtt_prefix_issues
from homeassistant.config_entries import ConfigEntryDisabler
from homeassistant.helpers import issue_registry as ir


class _QueryFacadeStub:
    """Query facade stub exposing methods moved from CentralUnit."""

    def __init__(self, mock_dp: MagicMock, paths: list[str]) -> None:
        self._mock_dp = mock_dp
        self._paths = paths

    def get_generic_data_point(self, state_path: str):
        return self._mock_dp

    def get_state_paths(self, rpc_callback_supported: bool = True) -> list[str]:
        return list(self._paths)


class _CentralStub:
    """Very small central stub exposing only methods used by MQTTConsumer."""

    def __init__(self) -> None:
        paths = [
            "devices/INTF/ADDR:1/VALUES/STATE",
            "devices/INTF/ADDR:2/VALUES/LEVEL",
        ]
        # Mock data point with event method and device.client.capabilities.rpc_callback = False
        self._mock_dp = MagicMock()
        self._mock_dp.event = MagicMock()
        self._mock_dp.device.client.capabilities = MagicMock()
        self._mock_dp.device.client.capabilities.rpc_callback = False

        # Mock sysvar data point with event method
        self._mock_sv = MagicMock()
        self._mock_sv.event = MagicMock()

        # Mock hub_coordinator
        self.hub_coordinator = MagicMock()
        self.hub_coordinator.get_sysvar_data_point = MagicMock(return_value=self._mock_sv)

        # Query facade
        self.query_facade = _QueryFacadeStub(mock_dp=self._mock_dp, paths=paths)


def _msg(topic: str, payload: str):
    # The handlers only access .topic and .payload; keep it simple
    return SimpleNamespace(topic=topic, payload=payload.encode())


class TestMQTTConsumer:
    """Tests for MQTTConsumer class."""

    def test_device_message_handler_calls_central(self, hass) -> None:
        """Device message handler should pass v field to central.data_point_path_event."""
        hass.data["mqtt"] = SimpleNamespace()
        central = _CentralStub()
        consumer = MQTTConsumer(hass=hass, central=central, mqtt_prefix="prefix")

        topic = "prefix/devices/INTF/ADDR:1/VALUES/STATE"
        consumer._on_device_mqtt_msg_receive(_msg(topic, payload='{"v": true}'))  # pylint: disable=protected-access

        # Verify that the data point's event method was called with correct arguments
        central._mock_dp.event.assert_called_once()
        call_kwargs = central._mock_dp.event.call_args.kwargs
        assert call_kwargs["value"] is True
        assert "received_at" in call_kwargs

    @pytest.mark.asyncio
    async def test_subscribe_and_unsubscribe_when_mqtt_available(self, hass, monkeypatch) -> None:
        """It should subscribe and then unsubscribe when MQTT is configured in hass.data."""
        # Provide dummy mqtt marker so _mqtt_is_configured returns True
        hass.data["mqtt"] = SimpleNamespace(client=object())

        central = _CentralStub()
        consumer = MQTTConsumer(hass=hass, central=central, mqtt_prefix="hm")

        # Patch MQTT subscribe/unsubscribe helpers to no-ops so we don't require a real client
        from custom_components.homematicip_local import mqtt as hm_mqtt

        def _noop(*args, **kwargs):
            return None

        async def _async_noop(*args, **kwargs):
            return None

        # Patch the symbols used by our module (not the HA module) so calls no-op
        monkeypatch.setattr(hm_mqtt, "async_subscribe_topics", _async_noop)
        monkeypatch.setattr(hm_mqtt, "async_unsubscribe_topics", _noop)
        # Provide a minimal mqtt client marker with .connected used by HA utils when reached
        hass.data["mqtt"] = SimpleNamespace(client=SimpleNamespace(connected=True))

        # Call subscribe: this will build topics and call into MQTT helpers. We don't assert
        # the helper internals here, just ensure no exceptions and that a sub_state is created.
        await consumer.subscribe()
        assert consumer._sub_state is not None  # pylint: disable=protected-access

        # Unsubscribe should call into MQTT unsubscribe helper when sub_state exists.
        consumer.unsubscribe()

    @pytest.mark.asyncio
    async def test_subscribe_noop_when_mqtt_not_available(self, hass) -> None:
        """If MQTT not set in hass.data, subscribe/unsubscribe should no-op without error."""
        hass.data.pop("mqtt", None)
        central = _CentralStub()
        consumer = MQTTConsumer(hass=hass, central=central, mqtt_prefix="")

        await consumer.subscribe()  # no-op
        consumer.unsubscribe()  # no-op

    def test_sysvar_message_handler_calls_central(self, hass) -> None:
        """Sysvar message handler should pass v field to central.sysvar_data_point_path_event."""
        hass.data["mqtt"] = SimpleNamespace()
        central = _CentralStub()
        consumer = MQTTConsumer(hass=hass, central=central, mqtt_prefix="")

        topic = "sysvar/state/INTF/NAME"
        consumer._on_sysvar_mqtt_msg_receive(_msg(topic, payload='{"v": 42}'))  # pylint: disable=protected-access

        # Verify that the sysvar data point's event method was called with correct arguments
        central._mock_sv.event.assert_called_once()
        call_kwargs = central._mock_sv.event.call_args.kwargs
        assert call_kwargs["value"] == 42
        assert "received_at" in call_kwargs


class TestPayload:
    """Whatever a topic carries, the consumer takes only a readable value."""

    @pytest.mark.parametrize("payload", ["", "no json", "[1]", "3", "null", "{}", '{"v": "' + "x" * 70000 + '"}'])
    def test_unusable_payload_is_ignored(self, hass, caplog, payload: str) -> None:
        caplog.set_level("INFO")
        central = _CentralStub()
        consumer = MQTTConsumer(hass=hass, central=central, mqtt_prefix="prefix")
        consumer._on_device_mqtt_msg_receive(_msg("prefix/devices/a", payload))  # pylint: disable=protected-access
        consumer._on_sysvar_mqtt_msg_receive(_msg("prefix/sysvar/a", payload))  # pylint: disable=protected-access
        central._mock_dp.event.assert_not_called()
        central.hub_coordinator.get_sysvar_data_point.assert_not_called()
        assert not caplog.records


class TestSharedPrefix:
    """Entries that listen on one prefix get a repair until they no longer do."""

    @staticmethod
    def _entry(hass, title: str, **data) -> MockConfigEntry:
        entry = MockConfigEntry(
            domain=DOMAIN,
            title=title,
            data={
                "instance_name": title,
                "host": "h",
                CONF_ADVANCED_CONFIG: {CONF_ENABLE_MQTT: True, CONF_MQTT_PREFIX: "p"},
                **data,
            },
        )
        entry.add_to_hass(hass)
        return entry

    @pytest.mark.asyncio
    async def test_issue_comes_and_goes(self, hass) -> None:
        one = self._entry(hass, "One")
        two = self._entry(hass, "[Two](x)")
        self._entry(hass, "Loom", **{CONF_BACKEND: BACKEND_LOOM})
        async_update_mqtt_prefix_issues(hass=hass)
        issues = ir.async_get(hass)
        issue = issues.async_get_issue(DOMAIN, f"{one.entry_id}_mqtt_prefix_shared")
        assert issue is not None
        assert issue.translation_placeholders["instance_name"] == "One"
        assert "](" not in issue.translation_placeholders["other"]
        assert len(issues.issues) == 2

        with patch("custom_components.homematicip_local.cleanup_files"):
            await hass.config_entries.async_remove(two.entry_id)
        assert not issues.issues

    @pytest.mark.asyncio
    async def test_own_prefixes_or_a_disabled_entry(self, hass) -> None:
        self._entry(hass, "One")
        self._entry(hass, "Two", **{CONF_ADVANCED_CONFIG: {CONF_ENABLE_MQTT: True, CONF_MQTT_PREFIX: "q"}})
        self._entry(hass, "Three", **{CONF_ADVANCED_CONFIG: {CONF_MQTT_PREFIX: "p"}})
        MockConfigEntry(
            domain=DOMAIN,
            title="Four",
            disabled_by=ConfigEntryDisabler.USER,
            data={CONF_ADVANCED_CONFIG: {CONF_ENABLE_MQTT: True, CONF_MQTT_PREFIX: "p"}},
        ).add_to_hass(hass)
        async_update_mqtt_prefix_issues(hass=hass)
        assert not ir.async_get(hass).issues
