"""
Tests for diagnostics module to achieve 100% coverage.

This suite validates:
- async_get_config_entry_diagnostics composes the diagnostics payload and redacts sensitive config fields.
- The payload degrades gracefully on the openccu-loom backend, whose compat
  adapter exposes neither a device registry nor a metrics aggregator.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
import json
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

from openccu_data.diagnosis import DiagnosisObject
from openccu_loom_client.wire.rest import CCUReport
import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.homematicip_local.const import (
    CONF_LOOM_BOX_PASSWORD,
    CONF_LOOM_BOX_TOKEN,
    CONF_LOOM_BOX_USERNAME,
    CONF_LOOM_TOKEN,
    DOMAIN,
)
from custom_components.homematicip_local.diagnostics import (
    _identifier_pattern,
    _mask,
    _public_reports,
    async_get_config_entry_diagnostics,
)
from homeassistant.config_entries import ConfigEntryState

from tests.helper import loom_incident_store

# A public report as the daemon serves it: identifiers tokenised, no salt.
_PUBLIC_REPORT: dict[str, Any] = {
    "schema": "openccu-loom.report/v1",
    "id": "r-20261219-2",
    "kind": "ccu-reachability",
    "variant": "public",
    "scope": {"central": "central-1a2b"},
    "trigger": "diagnosis",
    "start": "2026-12-19T08:00:00Z",
    "end": "2026-12-19T08:10:00Z",
    "outcome": "failed",
    "module": {"version": "0.121.0", "go_version": "go1.27.4", "os": "linux", "arch": "arm64"},
    "backend": {
        "system_type": "ccu",
        "host": "host-1a2b",
        "interfaces": [{"id": "iface-1a2b", "type": "HmIP-RF", "transport": "xmlrpc", "tls": False}],
    },
    "topology": {
        "listeners": [{"protocol": "xmlrpc", "bound": True}],
        "advertised_host_source": "override",
        "allow_list": True,
        "deployment": "docker",
    },
    "steps": [],
    "calls": [],
    "log": [],
    "findings": [],
}


@dataclass
class _SystemInformation:
    """Minimal dataclass mimicking the central system information object."""

    serial: str
    version: str


def _device(*, address: str, model: str = "HmIP-BSM") -> MagicMock:
    """Return a device mock with the two attributes diagnostics reads."""
    device = MagicMock()
    device.address = address
    device.model = model
    return device


class TestAsyncGetConfigEntryDiagnostics:
    """Tests for async_get_config_entry_diagnostics function."""

    async def test_an_entry_without_a_central_says_why(self, hass) -> None:
        """An entry whose setup failed still offers a download, with the reason in it."""
        entry = MockConfigEntry(domain=DOMAIN, data={"host": "ccu", "password": "secret"})
        entry.add_to_hass(hass)
        entry.mock_state(hass, ConfigEntryState.SETUP_RETRY, reason="No route to the CCU")
        diag = await async_get_config_entry_diagnostics(hass, entry)
        assert diag["entry_state"] == {"state": "setup_retry", "reason": "No route to the CCU"}
        assert diag["config"]["data"]["password"] == "**REDACTED**"

    @pytest.mark.asyncio
    async def test_compiles_payload_and_redacts(self, hass, mock_loaded_config_entry) -> None:
        """It should build diagnostics payload and redact username/password from config."""
        entry = mock_loaded_config_entry
        control_unit = entry.runtime_data

        # Mock device_registry.models
        mock_device_registry = MagicMock()
        mock_device_registry.models = ("HmIP-SMI", "HmIP-SWDO")
        control_unit.central.device_registry = mock_device_registry

        # Provide a minimal dataclass for system_information to satisfy asdict(...)
        control_unit.central.system_information = _SystemInformation(serial="ABC123", version="1.2.3")

        # Mock health.to_dict()
        mock_health = MagicMock()
        mock_health.to_dict.return_value = {
            "overall_score": 100,
            "clients_total": 1,
            "clients_healthy": 1,
        }
        control_unit.central.health = mock_health

        # The overview as both backends serialise it; diagnostics drop the catalog.
        control_unit.central.feature_overview.as_dict.return_value = {
            "variant": "openccu",
            "path": "direct",
            "features": [{"key": "hub.sysvars", "available": True}],
            "catalog": {"schema_version": 1},
        }

        # Mock metrics_aggregator.snapshot().to_dict()
        mock_metrics_snapshot = MagicMock()
        mock_metrics_snapshot.to_dict.return_value = {
            "timestamp": "2025-01-01T00:00:00",
            "rpc": {"total_requests": 100},
            "events": {"total_published": 50},
            "cache": {"overall_hit_rate": 0.95},
            "health": {"overall_score": 100},
            "recovery": {"attempts_total": 0},
            "model": {"devices_total": 10},
            "services": {"total_calls": 25},
        }
        mock_metrics_aggregator = MagicMock()
        mock_metrics_aggregator.snapshot.return_value = mock_metrics_snapshot
        control_unit.central.metrics_aggregator = mock_metrics_aggregator

        # Mock cache_coordinator.incident_store.get_diagnostics() (async method)
        mock_incident_store = MagicMock()
        mock_incident_store.get_diagnostics = AsyncMock(return_value={"incidents": []})
        mock_cache_coordinator = MagicMock()
        mock_cache_coordinator.incident_store = mock_incident_store
        control_unit.central.cache_coordinator = mock_cache_coordinator

        # Mock client_coordinator.clients with command_throttle properties
        mock_throttle = MagicMock()
        mock_throttle.interval = 0.5
        mock_throttle.is_enabled = True
        mock_throttle.queue_size = 0
        mock_throttle.throttled_count = 10
        mock_throttle.critical_count = 2
        mock_throttle.burst_count = 1
        mock_throttle.burst_threshold = 5
        mock_throttle.burst_window = 0.5

        mock_client = MagicMock()
        mock_client.interface_id = "HmIP-RF"
        mock_client.command_throttle = mock_throttle

        mock_client_coordinator = MagicMock()
        mock_client_coordinator.clients = (mock_client,)
        control_unit.central.client_coordinator = mock_client_coordinator

        # Two CUxD devices among three. The shape is what identifies the family
        # (``CUX`` + two-digit type + five-digit running number), so the third
        # address must not match on the prefix alone.
        control_unit.central.device_coordinator.devices = (
            _device(address="VCU0000001"),
            _device(address="CUX2801001"),
            _device(address="CUX9000123"),
        )
        control_unit.config.backend = "ccu"
        del control_unit.central.daemon_central_count
        del control_unit.central.get_public_diagnostic_report
        control_unit.open_diagnoses = {}

        diag = await async_get_config_entry_diagnostics(hass, entry)

        # Config redaction: ensure sensitive fields are not equal to the original ones
        cfg = diag["config"]
        assert cfg["data"]["username"] != entry.data["username"]
        assert cfg["data"]["password"] != entry.data["password"]

        # Models are present
        assert diag["models"] == ("HmIP-SMI", "HmIP-SWDO")

        # System information present and shaped as a dict derived from dataclass
        assert isinstance(diag["system_information"], dict)
        assert diag["system_information"]["version"] == "1.2.3"
        assert diag["diagnoses"] == []
        assert "diagnostic_reports" not in diag
        # Serial should be redacted
        assert diag["system_information"]["serial"] != "ABC123"

        # System health present (from to_dict())
        assert "system_health" in diag
        assert diag["system_health"]["overall_score"] == 100
        assert diag["feature_overview"] == {
            "variant": "openccu",
            "path": "direct",
            "features": [{"key": "hub.sysvars", "available": True}],
        }

        # Metrics present with expected structure (from to_dict())
        assert "metrics" in diag
        assert "timestamp" in diag["metrics"]
        assert "rpc" in diag["metrics"]
        assert "events" in diag["metrics"]
        assert "cache" in diag["metrics"]
        assert "health" in diag["metrics"]
        assert "recovery" in diag["metrics"]
        assert "model" in diag["metrics"]
        assert "services" in diag["metrics"]

        # Command throttle statistics present
        assert "command_throttle" in diag
        assert "HmIP-RF" in diag["command_throttle"]
        throttle_data = diag["command_throttle"]["HmIP-RF"]
        assert throttle_data["interval"] == 0.5
        assert throttle_data["is_enabled"] is True
        assert throttle_data["queue_size"] == 0
        assert throttle_data["throttled_count"] == 10
        assert throttle_data["critical_count"] == 2
        assert throttle_data["burst_count"] == 1
        assert throttle_data["burst_threshold"] == 5
        assert throttle_data["burst_window"] == 0.5

        # The deployment shape: what an architecture review could not measure
        # from the repositories, answerable from a dump the user attaches.
        assert diag["deployment"]["backend"] == "ccu"
        assert diag["deployment"]["cuxd_devices"] == 2
        # A central without the loom adapter's counter omits the key rather
        # than reporting a zero that would read as "one CCU".
        assert "daemon_centrals" not in diag["deployment"]

    @pytest.mark.asyncio
    async def test_degrades_on_loom_shaped_central(self, hass, mock_loaded_config_entry) -> None:
        """It should build a payload when the central lacks the ccu-only surfaces.

        The openccu-loom compat adapter exposes neither ``device_registry`` nor
        ``metrics_aggregator``; the diagnostics download must degrade instead of
        raising ``AttributeError``.
        """
        entry = mock_loaded_config_entry
        control_unit = entry.runtime_data
        central = control_unit.central

        # A deleted MagicMock attribute raises AttributeError on access — the
        # exact shape of the loom compat adapter for these two members.
        del central.device_registry
        del central.metrics_aggregator

        central.device_coordinator.devices = (
            _device(address="VCU0000002", model="HmIP-SWDO"),
            _device(address="VCU0000003", model="HmIP-BSM"),
        )
        central.daemon_central_count = 2
        control_unit.config.backend = "openccu-loom"
        # The open diagnoses in their wire form, ordered by key.
        diagnosis_wire = {
            "key": "ccu-reachability|ccu-main",
            "code": "ccu-booting",
            "parent": [],
            "kind": "ccu-reachability",
            "severity": "warning",
            "responsibility": "none",
            "shared": ["ccu"],
            "likely": False,
            "scope": {"central": "ccu-main"},
            "placeholders": {"central": "ccu-main"},
            "state": "open",
            "since": "2026-12-19T10:00:00Z",
            "report_id": _PUBLIC_REPORT["id"],
        }
        diagnosis = DiagnosisObject.from_wire(diagnosis_wire)
        control_unit.open_diagnoses = {diagnosis.key: diagnosis}
        central.get_public_diagnostic_report = AsyncMock(return_value=CCUReport.model_validate(_PUBLIC_REPORT))

        central.system_information = _SystemInformation(serial="ABC123", version="1.2.3")

        mock_health = MagicMock()
        mock_health.to_dict.return_value = {"overall_score": 100}
        central.health = mock_health
        central.feature_overview.as_dict.return_value = {"variant": "openccu_lite", "path": "loom", "catalog": None}

        # The real compat incident store over the real operations layer: the
        # daemon's array went through ``dict()`` there and failed the whole
        # download with HTTP 500 once one incident was recorded (#1368). An
        # incident without ``detail`` (the daemon omits it when empty) is the
        # shape from that report.
        incident = {
            "id": "7",
            "when": "2026-11-12T06:54:00Z",
            "component": "home/home-HmIP-RF",
            "severity": "warning",
            "summary": "ping/pong: pending TTL exceeded",
        }
        mock_cache_coordinator = MagicMock()
        mock_cache_coordinator.incident_store = loom_incident_store(incidents=[incident])
        central.cache_coordinator = mock_cache_coordinator

        mock_client_coordinator = MagicMock()
        mock_client_coordinator.clients = ()
        central.client_coordinator = mock_client_coordinator

        diag = await async_get_config_entry_diagnostics(hass, entry)

        # Models fall back to the device-derived set, sorted and deduplicated.
        assert diag["models"] == ("HmIP-BSM", "HmIP-SWDO")
        # The central is the name the user gave the CCU.
        assert diag["diagnoses"] == [
            {
                **diagnosis_wire,
                "key": "ccu-reachability|**REDACTED**",
                "scope": {"central": "**REDACTED**"},
                "placeholders": {"central": "**REDACTED**"},
            }
        ]
        central.get_public_diagnostic_report.assert_awaited_once_with(report_id=_PUBLIC_REPORT["id"])
        assert diag["diagnostic_reports"] == [_PUBLIC_REPORT]
        # No in-process metrics aggregator -> no metrics section.
        assert "metrics" not in diag
        assert diag["system_health"] == {"overall_score": 100}
        assert diag["feature_overview"] == {"variant": "openccu_lite", "path": "loom"}
        # aiohomematic's keys; a daemon before REST API 16.4.0 sends no type
        # and no interface_id, so both stay None and no type is counted.
        assert diag["incident_store"] == {
            "total_incidents": 1,
            "incidents_by_type": {},
            "incidents_by_severity": {"warning": 1},
            "recent_incidents": [
                {
                    "incident_id": "7",
                    "timestamp": "2026-11-12T06:54:00Z",
                    "type": None,
                    "severity": "warning",
                    "interface_id": None,
                    "message": "ping/pong: pending TTL exceeded",
                    "context": {"component": "home/home-HmIP-RF"},
                    "journal_excerpt": [],
                }
            ],
        }
        assert diag["command_throttle"] == {}
        # The loom adapter publishes the central count, so it is carried —
        # this is the case that makes "is anyone on a multi-CCU daemon?"
        # answerable from a dump the user attaches to a report.
        assert diag["deployment"] == {
            "backend": "openccu-loom",
            "cuxd_devices": 0,
            "daemon_centrals": 2,
        }


class TestLoomSecretsRedacted:
    """The loom backend's own secrets never reach a diagnostics dump."""

    @pytest.mark.asyncio
    async def test_box_account_and_token_are_redacted(self, hass) -> None:
        entry = MockConfigEntry(
            domain=DOMAIN,
            data={
                "host": "box.local",
                CONF_LOOM_TOKEN: "secret-token",
                CONF_LOOM_BOX_TOKEN: "olt_0123456789abcdef0123456789abcdef",
                CONF_LOOM_BOX_USERNAME: "boxadmin",
                CONF_LOOM_BOX_PASSWORD: "secret-box-password",
            },
        )
        central = MagicMock()
        del central.device_registry
        del central.metrics_aggregator
        central.device_coordinator.devices = ()
        central.system_information = _SystemInformation(serial="ABC123", version="1.2.3")
        central.cache_coordinator.incident_store.get_diagnostics = AsyncMock(return_value={})
        central.client_coordinator.clients = ()
        control_unit = MagicMock()
        control_unit.central = central
        entry.runtime_data = control_unit

        diag = await async_get_config_entry_diagnostics(hass, entry)

        data = diag["config"]["data"]
        assert data["host"] == "**REDACTED**"
        for key in (CONF_LOOM_TOKEN, CONF_LOOM_BOX_TOKEN, CONF_LOOM_BOX_USERNAME, CONF_LOOM_BOX_PASSWORD):
            assert data[key] == "**REDACTED**", key
        assert "secret-box-password" not in repr(diag)


class TestPublicReports:
    """The reports in the download are bounded and a missing one never fails it."""

    async def test_a_failed_read_is_listed_with_its_error(self) -> None:
        async def get_report(*, report_id: str) -> CCUReport:
            if report_id == "gone":
                raise LookupError("404")
            return CCUReport.model_validate({**_PUBLIC_REPORT, "id": report_id})

        reports = await _public_reports(get_report=get_report, report_ids=["gone", "r1"])

        assert reports[0] == {"report_id": "gone", "error": "LookupError: 404"}
        assert reports[1]["id"] == "r1"

    async def test_a_slow_read_times_out(self) -> None:
        async def get_report(*, report_id: str) -> CCUReport:
            await asyncio.sleep(1)
            raise AssertionError("not reached")

        with patch("custom_components.homematicip_local.diagnostics._REPORT_TIMEOUT", 0.01):
            reports = await _public_reports(get_report=get_report, report_ids=["slow"])

        assert reports == [{"report_id": "slow", "error": "TimeoutError: "}]

    async def test_at_most_five_distinct_reports(self) -> None:
        get_report = AsyncMock(return_value=CCUReport.model_validate(_PUBLIC_REPORT))

        await _public_reports(get_report=get_report, report_ids=["a", "a", "b", "c", "d", "e", "f"])

        assert [call.kwargs["report_id"] for call in get_report.await_args_list] == ["a", "b", "c", "d", "e"]


class TestInstallationIsMasked:
    """A dump attached to a public issue does not name the CCU, its address or its devices."""

    def test_a_plain_word_as_host_is_masked_in_a_url_only(self) -> None:
        pattern = _identifier_pattern(hosts=("ccu",), identifiers=())
        assert pattern is not None
        masked = _mask(value=["http://ccu:80", "ccu-reachability"], pattern=pattern, masks={})
        assert masked == ["http://**identifier 1**:80", "ccu-reachability"]

    @pytest.mark.asyncio
    async def test_identifiers_are_masked_wherever_they_appear(self, hass) -> None:
        entry = MockConfigEntry(
            domain=DOMAIN,
            unique_id="3014F711A0ABCDEF12",
            data={
                "host": "ccu.example",
                "callback_host": "10.0.0.7",
                "loom_instance_id": "f" * 32,
                "instance_name": "Home",
            },
        )
        entry.add_to_hass(hass)
        central = MagicMock()
        del central.metrics_aggregator
        del central.get_public_diagnostic_report
        central.device_registry.models = ("HmIP-BSM",)
        central.device_coordinator.devices = (_device(address="VCU0000001"), _device(address="VCU00000011"))
        central.system_information = _SystemInformation(serial="A0ABCDEF12", version="1.2.3")
        central.health.to_dict.return_value = {"VCU0000001": 1, "hosts": ("http://ccu.example:80/", "10.0.0.7")}
        central.feature_overview.as_dict.return_value = {}
        central.cache_coordinator.incident_store.get_diagnostics = AsyncMock(
            return_value={"messages": ["vcu0000001:1 and VCU00000011:2", "a0abcdef12 3014F711A0ABCDEF12"]}
        )
        central.client_coordinator.clients = ()
        control_unit = MagicMock()
        control_unit.central = central
        control_unit.open_diagnoses = {}
        entry.runtime_data = control_unit
        entry.mock_state(hass, ConfigEntryState.LOADED)

        diag = await async_get_config_entry_diagnostics(hass, entry)
        text = json.dumps(diag, default=str).lower()

        for identifier in ("vcu0000001", "a0abcdef12", "ccu.example", "10.0.0.7", "f" * 32):
            assert identifier not in text
        assert '"home"' in text
        # One device keeps one replacement, so its lines still belong together.
        first, second = (part.split(":")[0] for part in diag["incident_store"]["messages"][0].split(" and "))
        assert first in diag["system_health"]
        assert first != second

    def test_nothing_to_mask(self) -> None:
        assert _identifier_pattern(hosts=("",), identifiers=("",)) is None
