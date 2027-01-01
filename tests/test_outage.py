"""What Home Assistant shows while the CCU or the openccu-loom daemon is away, and after it is back."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock, PropertyMock, patch

from openccu_loom_client.wire.enums import CentralState as LoomCentralState
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_capture_events

from aiohomematic.central.events import DeviceLifecycleEventType
from aiohomematic.const import CentralState, FailureReason
from custom_components.homematicip_local import mqtt as hm_mqtt
from custom_components.homematicip_local.const import BACKEND_CCU, BACKEND_LOOM, DOMAIN
from custom_components.homematicip_local.control_unit import BaseControlUnit, ControlUnit, signal_central_state_changed
from custom_components.homematicip_local.mqtt import MQTTConsumer
from homeassistant.config_entries import SIGNAL_CONFIG_ENTRY_CHANGED, ConfigEntryChange, ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send

from tests import helper

ENTRY_ID = "e1"
TEST_DEVICES: set[str] = {"VCU3609622", "VCU4704397"}


def _control_unit(hass: HomeAssistant, *, backend: str = BACKEND_CCU) -> ControlUnit:
    """Return a control unit with what the handlers of the central's events use."""
    entry = MockConfigEntry(domain=DOMAIN, entry_id=ENTRY_ID, data={})
    entry.add_to_hass(hass)
    unit = object.__new__(ControlUnit)
    unit._hass = hass
    unit._entry_id = ENTRY_ID
    unit._instance_name = "attic"
    unit._enable_system_notifications = True
    unit._config = SimpleNamespace(backend=backend)  # type: ignore[assignment, misc]
    unit._central = MagicMock()  # type: ignore[misc]
    unit._central.device_coordinator.add_new_devices_manually = AsyncMock()
    unit._auto_confirm_until = None  # type: ignore[misc]
    unit._repair_callbacks = {}  # type: ignore[misc]
    unit._mqtt_consumer = None
    unit._mqtt_failure = None
    unit._outage_state = None
    unit._outage_reason = None
    unit._recovery_reported = False
    return unit


def _status(state: CentralState, reason: FailureReason | None = None, degraded: Any = None) -> Any:
    return SimpleNamespace(
        central_state=state,
        failure_reason=reason,
        failure_interface_id=None,
        degraded_interfaces=degraded,
        connection_state=None,
        client_state=None,
        callback_state=None,
        issues=(),
    )


def _moved(state: CentralState) -> Any:
    return SimpleNamespace(new_state=state)


def _issue(hass: HomeAssistant, name: str) -> ir.IssueEntry | None:
    return ir.async_get(hass).async_get_issue(DOMAIN, f"{ENTRY_ID}_{name}")


class TestLongOutage:
    """The recovery tries again every minute; the user is told once."""

    async def test_another_reason_updates_the_repair(self, hass: HomeAssistant) -> None:
        unit = _control_unit(hass)
        for reason in (FailureReason.NETWORK, FailureReason.INTERNAL):
            await unit._on_system_status(_status(CentralState.FAILED, reason))
        issue = _issue(hass, "central_failed")
        assert issue is not None
        assert issue.translation_key == "central_failed_internal"

    async def test_every_state_is_reported_once(self, hass: HomeAssistant, caplog: pytest.LogCaptureFixture) -> None:
        """Ten rounds are one error, one event for each state, and the first reason stays."""
        unit = _control_unit(hass)
        events = async_capture_events(hass, f"{DOMAIN}.central_state_changed")
        for round_no in range(10):
            reason = FailureReason.UNKNOWN if round_no else FailureReason.NETWORK
            await unit._on_system_status(_status(CentralState.FAILED, reason))
            await unit._on_central_state_changed(event=_moved(CentralState.RECOVERING))
        await hass.async_block_till_done()
        assert [event.data["new_state"] for event in events] == ["failed", "recovering"]
        assert len([record for record in caplog.records if record.levelname == "ERROR"]) == 1
        issue = _issue(hass, "central_failed")
        assert issue is not None
        assert issue.translation_key == "central_failed_network"

    async def test_next_outage_is_reported_again(self, hass: HomeAssistant) -> None:
        unit = _control_unit(hass)
        events = async_capture_events(hass, f"{DOMAIN}.central_state_changed")
        for _ in range(2):
            await unit._on_system_status(_status(CentralState.FAILED, FailureReason.NETWORK))
            await unit._on_central_state_changed(event=_moved(CentralState.RUNNING))
        await hass.async_block_till_done()
        assert [event.data["new_state"] for event in events] == ["failed", "running"] * 2
        assert _issue(hass, "central_failed") is None

    @pytest.mark.parametrize(
        "refused",
        [
            _status(CentralState.FAILED, FailureReason.AUTH),
            _status(CentralState.DEGRADED, degraded={"HmIP-RF": FailureReason.AUTH}),
        ],
        ids=["failed", "degraded"],
    )
    async def test_refused_credential_is_never_a_repetition(self, hass: HomeAssistant, refused: Any) -> None:
        """A password changed during the outage still starts the reauthentication."""
        unit = _control_unit(hass)
        await unit._on_system_status(_status(refused.central_state, FailureReason.NETWORK))
        with patch.object(MockConfigEntry, "async_start_reauth") as reauth:
            await unit._on_system_status(refused)
        reauth.assert_called_once()


class TestLoomOutage:
    """The loom client only changes its state, and its entities keep their values."""

    @pytest.mark.parametrize("state", [CentralState.DEGRADED, CentralState.FAILED])
    async def test_daemon_without_its_ccu_is_not_a_lost_daemon(self, hass: HomeAssistant, state: CentralState) -> None:
        """The daemon passes on the state of its CCU; the diagnosis of the daemon is the repair for that."""
        unit = _control_unit(hass, backend=BACKEND_LOOM)
        unit._central.state = LoomCentralState.Running
        events = async_capture_events(hass, f"{DOMAIN}.central_state_changed")
        for _ in range(2):
            await unit._on_central_state_changed(event=_moved(state))
            await unit._on_central_state_changed(event=_moved(CentralState.RECOVERING))
        await hass.async_block_till_done()
        assert [event.data["new_state"] for event in events] == [state.value, "recovering"]
        assert not ir.async_get(hass).issues

    async def test_outage_is_reported_and_withdrawn(self, hass: HomeAssistant) -> None:
        unit = _control_unit(hass, backend=BACKEND_LOOM)
        unit._central.state = LoomCentralState.Degraded
        events = async_capture_events(hass, f"{DOMAIN}.central_state_changed")
        await unit._on_central_state_changed(event=_moved(CentralState.DEGRADED))
        issue = _issue(hass, "central_degraded")
        assert issue is not None
        assert issue.translation_key == "loom_connection_lost"
        await unit._on_central_state_changed(event=_moved(CentralState.RUNNING))
        assert _issue(hass, "central_degraded") is None
        await hass.async_block_till_done()
        assert [event.data["new_state"] for event in events] == ["degraded", "running"]

    async def test_refused_token_replaces_the_report(self, hass: HomeAssistant) -> None:
        """The client degrades first and names the reason afterwards."""
        unit = _control_unit(hass, backend=BACKEND_LOOM)
        unit._central.state = LoomCentralState.Degraded
        await unit._on_central_state_changed(event=_moved(CentralState.DEGRADED))
        with patch.object(MockConfigEntry, "async_start_reauth") as reauth:
            await unit._on_system_status(_status(CentralState.DEGRADED, degraded={"HmIP-RF": FailureReason.AUTH}))
        reauth.assert_called_once()
        assert _issue(hass, "central_degraded") is None


class TestKnownDevices:
    """Devices the CCU announces again after its cache is gone are not new."""

    async def test_known_device_needs_no_repair(self, hass: HomeAssistant) -> None:
        """The daemon names the interface itself, so only the address tells."""
        unit = _control_unit(hass, backend=BACKEND_LOOM)
        dr.async_get(hass).async_get_or_create(
            config_entry_id=ENTRY_ID, identifiers={(DOMAIN, "VCU0000001@attic-HmIP-RF")}
        )
        await unit._on_device_lifecycle(
            SimpleNamespace(  # type: ignore[arg-type]
                event_type=DeviceLifecycleEventType.DELAYED,
                device_addresses=("VCU0000001", "VCU0000002"),
                interface_id="daemon-HmIP-RF",
            )
        )
        unit._central.device_coordinator.add_new_devices_manually.assert_awaited_once_with(
            interface_id="daemon-HmIP-RF", address_names={"VCU0000001": ""}
        )
        issues = [issue_id for _, issue_id in ir.async_get(hass).issues if "devices_delayed" in issue_id]
        assert issues == ["devices_delayed|daemon-HmIP-RF|VCU0000002"]


class TestEntities:
    """Entities of a real entry follow the connection."""

    async def test_hub_entities_follow_the_central(self, factory_ccu: helper.Factory) -> None:
        """A system variable does not show its last value as the current one during an outage."""
        hass, control = await factory_ccu.setup_environment(TEST_DEVICES)
        entity_ids = [state.entity_id for state in hass.states.async_all("sensor") if "_sv_" in state.entity_id]
        assert entity_ids
        before = {entity_id: hass.states.get(entity_id).state for entity_id in entity_ids}  # type: ignore[union-attr]
        assert STATE_UNAVAILABLE not in before.values()
        signal = signal_central_state_changed(entry_id=factory_ccu.mock_config_entry.entry_id)
        with patch.object(type(control.central), "available", PropertyMock(return_value=False)):
            async_dispatcher_send(hass, signal)
            await hass.async_block_till_done()
            assert {hass.states.get(entity_id).state for entity_id in entity_ids} == {STATE_UNAVAILABLE}  # type: ignore[union-attr]
        async_dispatcher_send(hass, signal)
        await hass.async_block_till_done()
        assert {entity_id: hass.states.get(entity_id).state for entity_id in entity_ids} == before  # type: ignore[union-attr]


class TestMqtt:
    """Nothing polls CUxD and CCU-Jack with MQTT on, so a missing subscription freezes their values."""

    @pytest.fixture
    def subscribed(self, hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
        """Return the topics that are subscribed, as Home Assistant's helpers keep them."""
        topics: dict[str, Any] = {}

        def _prepare(_hass: HomeAssistant, _old: Any, new: dict[str, Any]) -> dict[str, Any]:
            topics.clear()
            topics.update({value["topic"]: value["msg_callback"] for value in new.values()})
            return new

        monkeypatch.setattr(hm_mqtt, "async_prepare_subscribe_topics", _prepare)
        monkeypatch.setattr(hm_mqtt, "async_subscribe_topics", AsyncMock())
        monkeypatch.setattr(hm_mqtt, "async_unsubscribe_topics", lambda _hass, _state: topics.clear())
        return topics

    async def test_device_that_comes_later_is_subscribed(self, hass: HomeAssistant, subscribed: dict[str, Any]) -> None:
        """The CCU was off at the start, or a device was added."""
        hass.data["mqtt"] = SimpleNamespace()
        unit = _control_unit(hass)
        unit._central.query_facade.get_state_paths.return_value = ()
        unit._mqtt_consumer = MQTTConsumer(hass=hass, central=unit._central, mqtt_prefix="")
        await unit._async_subscribe_mqtt()
        path = "device/status/CUX2801001/1/STATE"
        assert path not in subscribed

        unit._central.query_facade.get_state_paths.return_value = (path,)
        await unit._on_data_points_created(SimpleNamespace(new_data_points={}))  # type: ignore[arg-type]
        assert path in subscribed

        unit._mqtt_consumer.unsubscribe()
        await unit._async_subscribe_mqtt()
        assert subscribed == {}

    async def test_mqtt_that_comes_later_is_used(
        self, hass: HomeAssistant, subscribed: dict[str, Any], caplog: pytest.LogCaptureFixture
    ) -> None:
        """Without MQTT the log says so once, and the subscription follows as soon as it is there."""
        unit = _control_unit(hass)
        unit._central.query_facade.get_state_paths.return_value = ("a/b",)
        unit._mqtt_consumer = MQTTConsumer(hass=hass, central=unit._central, mqtt_prefix="")
        for _ in range(2):
            await unit._async_subscribe_mqtt()
        assert caplog.text.count("the MQTT integration is not set up") == 1
        assert not subscribed

        hass.data["mqtt"] = SimpleNamespace()
        await unit._async_subscribe_mqtt()
        assert "a/b" in subscribed

    async def test_start_follows_the_mqtt_integration(self, hass: HomeAssistant, subscribed: dict[str, Any]) -> None:
        """From the start to the stop the control unit listens for the entry of the MQTT integration."""
        unit = _control_unit(hass)
        unit._central.query_facade.get_state_paths.return_value = ("a/b",)
        unit._subscription_group = MagicMock()  # type: ignore[misc]
        unit._diagnosis_repairs = MagicMock()  # type: ignore[misc]
        unit._orphan_cleanup_unsub = unit._mqtt_entry_unsub = None
        unit._enable_mqtt = True
        unit._mqtt_prefix = ""
        mqtt_entry = MockConfigEntry(domain="mqtt", state=ConfigEntryState.LOADED)
        with (
            patch.object(BaseControlUnit, "start_central", AsyncMock()),
            patch.object(BaseControlUnit, "stop_central", AsyncMock()),
            patch.object(ControlUnit, "_async_add_central_to_device_registry"),
        ):
            await unit.start_central()
            assert not subscribed
            hass.data["mqtt"] = SimpleNamespace()
            async_dispatcher_send(hass, SIGNAL_CONFIG_ENTRY_CHANGED, ConfigEntryChange.UPDATED, mqtt_entry)
            await hass.async_block_till_done()
            assert "a/b" in subscribed

            await unit.stop_central()
            async_dispatcher_send(hass, SIGNAL_CONFIG_ENTRY_CHANGED, ConfigEntryChange.UPDATED, mqtt_entry)
            await hass.async_block_till_done()
            assert not subscribed
