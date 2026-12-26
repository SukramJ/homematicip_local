"""Tests for the Repairs issues reconciled from the open diagnosis set (openccu-loom ADR 0098)."""

from __future__ import annotations

from datetime import UTC, datetime
import threading
from types import MappingProxyType, SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

from openccu_data.diagnosis import DiagnosisObject
from openccu_data.diagnosis_catalog import diagnosis_catalog, parse_diagnosis_catalog, raw_diagnosis_catalog
from openccu_loom_client.compat.aiohomematic.central.events import DiagnosesChangedEvent
import pytest
from pytest_homeassistant.common import MockConfigEntry

from aiohomematic.central.events import EventBus
from custom_components.homematicip_local.const import BACKEND_CCU, BACKEND_LOOM, DOMAIN
from custom_components.homematicip_local.control_unit import BaseControlUnit, ControlUnit
from custom_components.homematicip_local.diagnosis_repairs import (
    DIAGNOSIS_UNKNOWN_KEY,
    DiagnosisRepairs,
    diagnosis_issue_prefix,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

_CU = "custom_components.homematicip_local.control_unit"
_CENTRAL = "ccu-main"


def _diagnosis(
    *,
    code: str,
    key: str = "k1",
    interface_id: str | None = "ccu-main-HmIP-RF",
    severity: str = "error",
    parent: tuple[str, ...] = (),
    placeholders: dict[str, str] | None = None,
    state: str = "open",
) -> DiagnosisObject:
    scope: dict[str, Any] = {"central": _CENTRAL}
    if interface_id is not None:
        scope["interface_id"] = interface_id
    return DiagnosisObject.from_wire(
        {
            "key": key,
            "code": code,
            "parent": list(parent),
            "kind": "ccu-reachability",
            "severity": severity,
            "responsibility": "environment",
            "shared": [],
            "likely": False,
            "scope": scope,
            "placeholders": placeholders if placeholders is not None else {"central": _CENTRAL},
            "state": state,
            "since": "2026-12-19T10:00:00Z",
        }
    )


def _open_set(*diagnoses: DiagnosisObject) -> dict[str, DiagnosisObject]:
    return {diagnosis.key: diagnosis for diagnosis in diagnoses}


def _issues(hass: HomeAssistant, entry_id: str) -> dict[str, ir.IssueEntry]:
    prefix = diagnosis_issue_prefix(entry_id=entry_id)
    return {
        issue_id: issue
        for (domain, issue_id), issue in ir.async_get(hass).issues.items()
        if domain == DOMAIN and issue_id.startswith(prefix)
    }


@pytest.fixture
def entry(hass: HomeAssistant) -> MockConfigEntry:
    config_entry = MockConfigEntry(domain=DOMAIN, entry_id="entry1")
    config_entry.add_to_hass(hass)
    return config_entry


class TestReconcile:
    """The diagnosis issues of an entry equal its open set."""

    async def test_cleared_object_raises_no_issue(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )

        repairs.reconcile(open_set=_open_set(_diagnosis(code="ccu-booting", state="cleared")))

        assert _issues(hass, entry.entry_id) == {}

    async def test_code_change_on_the_same_key_replaces_the_issue(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )
        repairs.reconcile(open_set=_open_set(_diagnosis(code="ccu-booting")))

        repairs.reconcile(open_set=_open_set(_diagnosis(code="ccu-unreachable")))

        issues = _issues(hass, entry.entry_id)
        assert [issue.translation_key for issue in issues.values()] == ["diagnosis_ccu_unreachable"]

    async def test_creates_one_issue_per_open_diagnosis(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )

        repairs.reconcile(open_set=_open_set(_diagnosis(code="ccu-booting", severity="warning")))

        issues = _issues(hass, entry.entry_id)
        assert list(issues) == ["entry1_diagnosis_ccu-booting_ccu-main|ccu-main-HmIP-RF"]
        issue = next(iter(issues.values()))
        assert issue.translation_key == "diagnosis_ccu_booting"
        assert issue.severity == ir.IssueSeverity.WARNING
        assert issue.translation_placeholders == {"central": _CENTRAL}
        assert issue.is_fixable is False

    async def test_deletes_the_issue_of_a_closed_diagnosis(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )
        repairs.reconcile(
            open_set=_open_set(_diagnosis(code="ccu-booting", key="k1"), _diagnosis(code="ccu-unreachable", key="k2"))
        )

        repairs.reconcile(open_set=_open_set(_diagnosis(code="ccu-unreachable", key="k2")))

        assert [issue.translation_key for issue in _issues(hass, entry.entry_id).values()] == [
            "diagnosis_ccu_unreachable"
        ]

    async def test_empty_set_deletes_leftovers_of_an_earlier_session(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        ).reconcile(open_set=_open_set(_diagnosis(code="ccu-booting")))

        DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        ).reconcile(open_set={})

        assert _issues(hass, entry.entry_id) == {}

    async def test_every_severity_maps(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )

        repairs.reconcile(
            open_set=_open_set(
                _diagnosis(code="ccu-booting", key="w", interface_id="w", severity="warning"),
                _diagnosis(code="ccu-booting", key="e", interface_id="e", severity="error"),
                _diagnosis(code="ccu-booting", key="c", interface_id="c", severity="critical"),
            )
        )

        assert sorted(issue.severity for issue in _issues(hass, entry.entry_id).values()) == sorted(
            [ir.IssueSeverity.WARNING, ir.IssueSeverity.ERROR, ir.IssueSeverity.CRITICAL]
        )

    async def test_leaves_other_issues_alone(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        for issue_id in ("entry1_connection_failed_ccu-main-HmIP-RF", "entry2_diagnosis_ccu-booting_ccu-main"):
            ir.async_create_issue(
                hass, DOMAIN, issue_id, is_fixable=False, severity=ir.IssueSeverity.ERROR, translation_key="x"
            )

        DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        ).reconcile(open_set={})

        registry = ir.async_get(hass)
        assert registry.async_get_issue(DOMAIN, "entry1_connection_failed_ccu-main-HmIP-RF") is not None
        assert registry.async_get_issue(DOMAIN, "entry2_diagnosis_ccu-booting_ccu-main") is not None

    async def test_notifications_off_raises_none_and_withdraws(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        ).reconcile(open_set=_open_set(_diagnosis(code="ccu-booting")))

        DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=False, catalog=diagnosis_catalog()
        ).reconcile(open_set=_open_set(_diagnosis(code="ccu-booting")))

        assert _issues(hass, entry.entry_id) == {}


class TestTranslationKey:
    """An unknown code falls back to its nearest known ancestor, then to diagnosis_unknown."""

    async def test_catalogue_parent_chain_of_the_object_is_walked_in_order(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        # The pinned catalogue has no code with a parent yet; a synthetic one
        # that knows only the second ancestor proves the walk skips the first.
        raw = raw_diagnosis_catalog()
        raw["codes"] = {code: value for code, value in raw["codes"].items() if code == "ccu-unreachable"}
        catalog = parse_diagnosis_catalog(raw)
        repairs = DiagnosisRepairs(hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=catalog)

        repairs.reconcile(
            open_set=_open_set(_diagnosis(code="ccu-booting", parent=("ccu-booting-parent", "ccu-unreachable")))
        )

        assert [issue.translation_key for issue in _issues(hass, entry.entry_id).values()] == [
            "diagnosis_ccu_unreachable"
        ]

    async def test_unknown_code_uses_the_nearest_known_ancestor(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )

        repairs.reconcile(
            open_set=_open_set(_diagnosis(code="ccu-booting-slowly", parent=("ccu-also-new", "ccu-booting")))
        )

        assert [issue.translation_key for issue in _issues(hass, entry.entry_id).values()] == ["diagnosis_ccu_booting"]

    async def test_unknown_code_without_known_ancestor_is_diagnosis_unknown(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )

        repairs.reconcile(open_set=_open_set(_diagnosis(code="something-new", parent=("also-new",))))

        issue = next(iter(_issues(hass, entry.entry_id).values()))
        assert issue.translation_key == DIAGNOSIS_UNKNOWN_KEY
        assert issue.translation_placeholders == {"central": _CENTRAL, "code": "something-new"}


class TestReauth:
    """A catalogue action ``reauth`` starts reauthentication once per opening and still raises the issue."""

    async def test_code_without_action_starts_no_reauth(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )

        with patch.object(entry, "async_start_reauth") as start_reauth:
            repairs.reconcile(open_set=_open_set(_diagnosis(code="ccu-booting")))

        start_reauth.assert_not_called()

    async def test_reauth_action_starts_reauth_once(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        (code,) = self._reauth_codes()
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )

        with patch.object(entry, "async_start_reauth") as start_reauth:
            repairs.reconcile(open_set=_open_set(_diagnosis(code=code)))
            repairs.reconcile(open_set=_open_set(_diagnosis(code=code)))

        start_reauth.assert_called_once_with(hass)
        assert [issue.translation_key for issue in _issues(hass, entry.entry_id).values()] == [
            f"diagnosis_{code.replace('-', '_')}"
        ]

    async def test_reauth_ignores_notifications_off(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        (code,) = self._reauth_codes()
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=False, catalog=diagnosis_catalog()
        )

        with patch.object(entry, "async_start_reauth") as start_reauth:
            repairs.reconcile(open_set=_open_set(_diagnosis(code=code)))

        start_reauth.assert_called_once_with(hass)

    async def test_reauth_starts_again_after_the_diagnosis_closed(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        (code,) = self._reauth_codes()
        repairs = DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        )

        with patch.object(entry, "async_start_reauth") as start_reauth:
            repairs.reconcile(open_set=_open_set(_diagnosis(code=code)))
            repairs.reconcile(open_set={})
            repairs.reconcile(open_set=_open_set(_diagnosis(code=code)))

        assert start_reauth.call_count == 2

    def _reauth_codes(self) -> list[str]:
        return [code for code, entry in diagnosis_catalog().codes.items() if entry.action == "reauth"]


def _control_unit(*, hass: HomeAssistant, backend: str, central: Any) -> tuple[ControlUnit, EventBus]:
    """Return a control unit on a real event bus with its production DiagnosisRepairs."""
    bus = EventBus(task_scheduler=MagicMock())
    central.name = _CENTRAL
    central.event_bus = bus
    control_unit = object.__new__(ControlUnit)
    control_unit._config = SimpleNamespace(backend=backend)
    control_unit._hass = hass
    control_unit._entry_id = "entry1"
    control_unit._central = central
    control_unit._enable_mqtt = False
    control_unit._mqtt_consumer = None
    control_unit._orphan_cleanup_unsub = None
    control_unit._subscription_group = bus.create_subscription_group(name="homematicip_local")
    control_unit._diagnosis_repairs = DiagnosisRepairs(
        hass=hass, entry_id="entry1", notifications_enabled=True, catalog=diagnosis_catalog()
    )
    return control_unit, bus


async def _start(control_unit: ControlUnit) -> None:
    with (
        patch.object(BaseControlUnit, "start_central", AsyncMock()),
        patch.object(ControlUnit, "_async_add_central_to_device_registry"),
        patch.object(ControlUnit, "_async_signal_central_state_changed"),
        patch(f"{_CU}.async_call_later"),
    ):
        await control_unit.start_central()


class TestControlUnitWiring:
    """The production start_central reconciles at start and on every DiagnosesChangedEvent."""

    async def test_ccu_backend_without_diagnoses_withdraws_leftovers(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        DiagnosisRepairs(
            hass=hass, entry_id=entry.entry_id, notifications_enabled=True, catalog=diagnosis_catalog()
        ).reconcile(open_set=_open_set(_diagnosis(code="ccu-booting")))
        central = MagicMock(spec=["name", "event_bus"])
        control_unit, bus = _control_unit(hass=hass, backend=BACKEND_CCU, central=central)

        await _start(control_unit)

        assert _issues(hass, entry.entry_id) == {}
        assert bus.get_subscription_count(event_type=DiagnosesChangedEvent) == 0

    async def test_event_of_another_central_is_ignored(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        central = MagicMock()
        central.diagnoses = MappingProxyType({})
        control_unit, bus = _control_unit(hass=hass, backend=BACKEND_LOOM, central=central)
        await _start(control_unit)
        opened = _diagnosis(code="ccu-unreachable")

        await bus.publish(
            event=DiagnosesChangedEvent(
                timestamp=datetime.now(tz=UTC), central_name="other", changes=(opened,), open=_open_set(opened)
            )
        )

        assert _issues(hass, entry.entry_id) == {}

    async def test_loom_event_reconciles_against_its_open_set(
        self, hass: HomeAssistant, entry: MockConfigEntry
    ) -> None:
        central = MagicMock()
        central.diagnoses = MappingProxyType({})
        control_unit, bus = _control_unit(hass=hass, backend=BACKEND_LOOM, central=central)
        await _start(control_unit)
        opened = _diagnosis(code="ccu-unreachable")

        await bus.publish(
            event=DiagnosesChangedEvent(
                timestamp=datetime.now(tz=UTC), central_name=_CENTRAL, changes=(opened,), open=_open_set(opened)
            )
        )

        assert [issue.translation_key for issue in _issues(hass, entry.entry_id).values()] == [
            "diagnosis_ccu_unreachable"
        ]

    async def test_loom_start_reconciles_the_open_set(self, hass: HomeAssistant, entry: MockConfigEntry) -> None:
        central = MagicMock()
        central.diagnoses = MappingProxyType(_open_set(_diagnosis(code="ccu-booting")))
        control_unit, _ = _control_unit(hass=hass, backend=BACKEND_LOOM, central=central)

        await _start(control_unit)

        assert [issue.translation_key for issue in _issues(hass, entry.entry_id).values()] == ["diagnosis_ccu_booting"]


async def test_control_unit_loads_the_catalog_outside_the_event_loop(hass: HomeAssistant) -> None:
    """Creating the control unit must not read the catalogue file in the event loop."""
    loader_threads: list[int] = []

    def _raw() -> dict[str, Any]:
        loader_threads.append(threading.get_ident())
        return raw_diagnosis_catalog()

    config = MagicMock(hass=hass, entry_id="entry1", create_central=AsyncMock(return_value=MagicMock()))
    # The loader caches per process; only an empty cache shows where the file is read.
    diagnosis_catalog.cache_clear()
    with patch("openccu_data.diagnosis_catalog.raw_diagnosis_catalog", _raw):
        await ControlUnit.async_create(control_config=config)

    assert len(loader_threads) == 1
    assert loader_threads[0] != threading.get_ident()
