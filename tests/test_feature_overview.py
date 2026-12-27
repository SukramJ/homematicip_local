"""
Tests for the feature overview: the WebSocket command and the generated documentation.

The command hands ``central.feature_overview.as_dict()`` to the panel unchanged, on both
backends. The cases build the real overview objects of aiohomematic (path ``direct``) and
of openccu-loom-client's compat layer (path ``loom``), so a field the panel reads that one
side does not serialise, or a value that is not JSON, fails here and not in the browser.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import threading
from types import ModuleType
from typing import Any, cast
from unittest.mock import patch

from openccu_data import feature_catalog as feature_catalog_module
from openccu_data.feature_catalog import feature_catalog, raw_feature_catalog
from openccu_loom_client.compat.aiohomematic.central.feature_overview import (
    FeatureOverview as LoomOverview,
    FeatureState as LoomState,
    FeatureUnlock as LoomUnlock,
)
import pytest
from pytest_homeassistant.common import MockConfigEntry

from aiohomematic.central.feature_overview import (
    FeatureOverview as DirectOverview,
    FeatureState as DirectState,
    FeatureUnlock as DirectUnlock,
)
from aiohomematic.const import BackendVariant, CCUType, FeatureDelivery, FeatureReason, FeatureUnlockKind, Interface
from custom_components.homematicip_local.control_unit import ControlUnit
from custom_components.homematicip_local.support import async_get_feature_overview
from homeassistant.core import HomeAssistant

_SCRIPT = Path(__file__).resolve().parents[1] / "script" / "generate_feature_matrix.py"


def _load_script() -> ModuleType:
    """Import script/generate_feature_matrix.py, which is not a package module."""
    spec = importlib.util.spec_from_file_location("generate_feature_matrix", _SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _direct_overview() -> DirectOverview:
    """Return an aiohomematic overview of a plain CCU with one unavailable feature."""
    return DirectOverview(
        backend="CCU",
        variant=BackendVariant.CCU,
        path="direct",
        ccu_type=CCUType.CCU,
        is_ha_app=False,
        version="3.83.6",
        interfaces=(Interface.HMIP_RF,),
        polled_interfaces=(),
        value_change_supported=False,
        features=(
            DirectState(
                key="hub.sysvars", available=True, reason=None, delivery=FeatureDelivery.POLL, poll_interval_s=30
            ),
            DirectState(
                key="system.backup.create",
                available=False,
                reason=FeatureReason.NOT_SUPPORTED_BY_SYSTEM,
                delivery=FeatureDelivery.ON_DEMAND,
                unlock=(DirectUnlock(kind=FeatureUnlockKind.VARIANT, value="openccu"),),
            ),
        ),
        catalog=feature_catalog(),
    )


def _loom_overview() -> LoomOverview:
    """Return a loom overview of an openccu-lite box whose token lacks a scope."""
    return LoomOverview(
        backend="openccu-lite",
        variant="openccu_lite",
        path="loom",
        ccu_type="OpenCCU-lite",
        is_ha_app=False,
        version="1.0.0",
        interfaces=("HmIP-RF",),
        polled_interfaces=(),
        value_change_supported=None,
        features=(
            LoomState(key="hub.sysvars", available=True, reason=None, delivery="poll", poll_interval_s=30),
            LoomState(
                key="system.backup.create",
                available=False,
                reason="missing_scope",
                delivery="on_demand",
                unlock=(LoomUnlock(kind="scope", value="backup"),),
            ),
        ),
        catalog=raw_feature_catalog(),
    )


class TestWsGetFeatureOverview:
    """Tests for ws_get_feature_overview."""

    async def test_entry_not_found(
        self,
        hass: HomeAssistant,
        mock_loaded_config_entry: MockConfigEntry,
        hass_ws_client: Any,
    ) -> None:
        """An unknown entry id is answered with not_found."""
        client = await hass_ws_client(hass)
        await client.send_json(
            {"id": 1, "type": "homematicip_local/integration/get_feature_overview", "entry_id": "invalid_entry_id"}
        )

        response = await client.receive_json()
        assert response["success"] is False
        assert response["error"]["code"] == "not_found"

    @pytest.mark.parametrize(
        ("builder", "path", "variant", "reason", "unlock"),
        [
            (_direct_overview, "direct", "ccu", "not_supported_by_system", {"kind": "variant", "value": "openccu"}),
            (_loom_overview, "loom", "openccu_lite", "missing_scope", {"kind": "scope", "value": "backup"}),
        ],
        ids=["direct", "loom"],
    )
    async def test_serves_the_overview_of_either_backend(
        self,
        hass: HomeAssistant,
        mock_loaded_config_entry: MockConfigEntry,
        hass_ws_client: Any,
        builder: Any,
        path: str,
        variant: str,
        reason: str,
        unlock: dict[str, str],
    ) -> None:
        """Both backends' overviews reach the panel in the same JSON shape, catalog included."""
        control: ControlUnit = mock_loaded_config_entry.runtime_data
        control.central.feature_overview = builder()
        client = await hass_ws_client(hass)
        await client.send_json(
            {
                "id": 1,
                "type": "homematicip_local/integration/get_feature_overview",
                "entry_id": mock_loaded_config_entry.entry_id,
            }
        )
        response = await client.receive_json()

        assert response["success"] is True
        result = response["result"]
        assert set(result) == {
            "backend",
            "variant",
            "path",
            "ccu_type",
            "is_ha_app",
            "version",
            "interfaces",
            "polled_interfaces",
            "value_change_supported",
            "features",
            "catalog",
        }
        assert result["path"] == path
        assert result["variant"] == variant
        assert result["catalog"] == raw_feature_catalog()
        sysvars, backup = result["features"]
        assert sysvars == {
            "key": "hub.sysvars",
            "available": True,
            "reason": None,
            "delivery": "poll",
            "poll_interval_s": 30,
            "unlock": [],
        }
        assert backup["available"] is False
        assert backup["reason"] == reason
        assert backup["unlock"] == [unlock]
        assert "poll_interval_s" not in backup


def test_feature_matrix_docs_match_the_catalog() -> None:
    """The generated matrix includes in docs/includes/ match the pinned openccu-data catalog."""
    outdated = [
        file.name
        for file, content in _load_script().expected_files().items()
        if not file.exists() or file.read_text() != content
    ]
    assert outdated == [], f"outdated {outdated}: run `python3 script/generate_feature_matrix.py`"


async def test_overview_reads_the_catalog_outside_the_event_loop(hass: HomeAssistant) -> None:
    """Neither building nor serialising the direct overview may read the catalog file in the event loop."""
    reader_threads: list[int] = []
    read = feature_catalog_module._read

    def _read() -> str:
        reader_threads.append(threading.get_ident())
        return read()

    class _Central:
        """A central that builds its overview on access, as aiohomematic does."""

        @property
        def feature_overview(self) -> DirectOverview:
            """Return the overview."""
            feature_catalog_module.feature_catalog()
            return _direct_overview()

    # The parsed catalog is cached per process; only an empty cache shows where the file is read.
    feature_catalog_module.feature_catalog.cache_clear()
    with patch.object(feature_catalog_module, "_read", _read):
        overview = await async_get_feature_overview(hass=hass, central=cast("Any", _Central()))

    assert overview["catalog"] is not None
    assert reader_threads
    assert threading.get_ident() not in reader_threads
