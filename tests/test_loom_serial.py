"""Tests for following a changed CCU serial on the openccu-loom backend."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any
from unittest.mock import AsyncMock, Mock, patch

from openccu_loom_client import LoomEditorCentralUnresolvedError, LoomTransportError
import pytest
from pytest_homeassistant.common import MockConfigEntry
import pytest_socket

from aiohomematic.exceptions import NoConnectionException
from custom_components.homematicip_local.config_flow import DomainConfigFlow
from custom_components.homematicip_local.const import BACKEND_CCU, BACKEND_LOOM, CONF_BACKEND, DOMAIN
from custom_components.homematicip_local.control_unit import signal_central_state_changed
from custom_components.homematicip_local.loom_serial import (
    async_align_loom_serial,
    async_follow_loom_serial,
    loom_central_issue_id,
    reanchored_loom_unique_id,
)
from homeassistant.config_entries import SOURCE_IGNORE, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send

OLD = "openccu-pi"
NEW = "AB12CD34EF"
_D = DOMAIN


def _ccu(name: str, serial: str = "", key_serial: str | None = None) -> dict[str, Any]:
    """Return one entry of the daemon's CCU list."""
    return {"name": name, "serial": serial, "key_serial": key_serial}


@pytest.fixture
def list_ccus() -> Iterator[AsyncMock]:
    """Stand in for the daemon's CCU list."""
    with patch(
        "custom_components.homematicip_local.config_flow._async_loom_list_ccus", AsyncMock(return_value=[])
    ) as mock:
        yield mock


def _add_entry(hass: HomeAssistant, *, serial: str | None = OLD, resolve: Any = None) -> MockConfigEntry:
    """Add a loom entry whose daemon answers ``resolve`` to the serial lookup."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=serial,
        data={CONF_BACKEND: BACKEND_LOOM, "instance_name": "loom", "host": "127.0.0.1", "loom_token": "t"},
    )
    entry.add_to_hass(hass)
    entry.runtime_data = Mock()
    entry.runtime_data.central.editor.resolve_central = AsyncMock(
        side_effect=LoomEditorCentralUnresolvedError("no central") if resolve is None else resolve
    )
    return entry


def _issue(hass: HomeAssistant, entry: MockConfigEntry) -> ir.IssueEntry | None:
    """Return the entry's repair issue."""
    return ir.async_get(hass).async_get_issue(DOMAIN, loom_central_issue_id(entry_id=entry.entry_id))


class TestAlignLoomSerial:
    """``async_align_loom_serial`` follows the daemon's only central and never guesses."""

    async def test_asks_with_the_connection_of_the_entry(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        """The CCU list is read with the credential and host the entry runs on."""
        entry = _add_entry(hass)
        await async_align_loom_serial(hass=hass, entry=entry)
        kwargs = list_ccus.await_args.kwargs
        assert (kwargs["host"], kwargs["token"], kwargs["tls"], kwargs["verify_tls"]) == ("127.0.0.1", "t", True, True)

    async def test_ignored_discovery_does_not_hold_the_serial(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        """A dismissed discovery card of the same CCU does not block the change."""
        list_ccus.return_value = [_ccu("ccu", NEW)]
        MockConfigEntry(domain=DOMAIN, unique_id=NEW, source=SOURCE_IGNORE).add_to_hass(hass)
        entry = _add_entry(hass)
        await async_align_loom_serial(hass=hass, entry=entry)
        assert entry.unique_id == NEW
        assert hass.config_entries.async_entries(DOMAIN) == [entry]

    async def test_issue_is_withdrawn_once_the_serial_resolves(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        """Setting the key anchor in openccu-loom clears the repair."""
        list_ccus.return_value = [_ccu("a", NEW), _ccu("b", "FF00FF00FF")]
        entry = _add_entry(hass)
        await async_align_loom_serial(hass=hass, entry=entry)
        assert _issue(hass, entry) is not None

        entry.runtime_data.central.editor.resolve_central = AsyncMock(return_value="a")
        await async_align_loom_serial(hass=hass, entry=entry)
        assert _issue(hass, entry) is None

    async def test_matching_serial_changes_nothing(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        """A serial the daemon knows costs no CCU list and leaves the entry alone."""
        entry = _add_entry(hass, resolve=["ccu"])
        await async_align_loom_serial(hass=hass, entry=entry)
        assert entry.unique_id == OLD
        list_ccus.assert_not_awaited()

    async def test_several_centrals_raise_an_issue(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        """With more than one central the entry is kept and the user is asked."""
        list_ccus.return_value = [_ccu("a", NEW), _ccu("b", "FF00FF00FF")]
        entry = _add_entry(hass)
        await async_align_loom_serial(hass=hass, entry=entry)
        assert entry.unique_id == OLD
        issue = _issue(hass, entry)
        assert issue is not None
        assert issue.translation_placeholders is not None
        assert issue.config_entry_id == entry.entry_id
        assert issue.translation_placeholders["centrals"] == f"- a ({NEW})\n- b (FF00FF00FF)"

    async def test_single_central_is_taken_over(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        """The key anchor of the only central becomes the entry's serial, and its entities follow."""
        list_ccus.return_value = [_ccu("ccu", "LIVE000000", NEW)]
        entry = _add_entry(hass)
        reloaded = AsyncMock()
        entry.add_update_listener(reloaded)
        registry = er.async_get(hass)
        hub = registry.async_get_or_create("sensor", DOMAIN, f"{_D}_loom_{OLD}_sysvar_1", config_entry=entry)
        device = registry.async_get_or_create("sensor", DOMAIN, f"{_D}_loom_vcu1234567_1_state", config_entry=entry)

        await async_align_loom_serial(hass=hass, entry=entry)
        await hass.async_block_till_done()

        assert entry.unique_id == NEW
        assert registry.async_get(hub.entity_id).unique_id == f"{_D}_loom_{NEW.lower()}_sysvar_1"
        assert registry.async_get(device.entity_id).unique_id == f"{_D}_loom_vcu1234567_1_state"
        assert _issue(hass, entry) is None
        reloaded.assert_awaited_once()

    async def test_taken_entity_key_is_left_alone(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        """An entity already on the new key does not abort the change."""
        list_ccus.return_value = [_ccu("ccu", NEW)]
        entry = _add_entry(hass)
        registry = er.async_get(hass)
        registry.async_get_or_create("sensor", DOMAIN, f"{_D}_loom_{NEW.lower()}_sysvar_1", config_entry=entry)
        old = registry.async_get_or_create("sensor", DOMAIN, f"{_D}_loom_{OLD}_sysvar_1", config_entry=entry)
        await async_align_loom_serial(hass=hass, entry=entry)
        assert entry.unique_id == NEW
        assert registry.async_get(old.entity_id).unique_id == f"{_D}_loom_{OLD}_sysvar_1"

    async def test_taken_serial_raises_an_issue(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        """A serial another entry carries is not taken over."""
        list_ccus.return_value = [_ccu("ccu", NEW)]
        MockConfigEntry(domain=DOMAIN, unique_id=NEW.lower()).add_to_hass(hass)
        entry = _add_entry(hass)
        await async_align_loom_serial(hass=hass, entry=entry)
        assert entry.unique_id == OLD
        assert _issue(hass, entry) is not None

    @pytest.mark.parametrize(
        "ccus",
        [
            pytest.param([], id="no-central"),
            pytest.param([_ccu("ccu")], id="serial-not-readable"),
            pytest.param([_ccu("a", NEW), _ccu("b")], id="one-of-two-still-connecting"),
        ],
    )
    async def test_unknown_serials_change_nothing(
        self, hass: HomeAssistant, list_ccus: AsyncMock, ccus: list[dict[str, Any]]
    ) -> None:
        """What the daemon does not report yet is neither taken over nor complained about."""
        list_ccus.return_value = ccus
        entry = _add_entry(hass)
        await async_align_loom_serial(hass=hass, entry=entry)
        assert entry.unique_id == OLD
        assert _issue(hass, entry) is None

    @pytest.mark.parametrize("at", ["resolve", "list"])
    async def test_unreachable_daemon_changes_nothing(self, hass: HomeAssistant, list_ccus: AsyncMock, at: str) -> None:
        """A daemon that does not answer says nothing about the serial."""
        list_ccus.side_effect = NoConnectionException("down")
        entry = _add_entry(hass, resolve=LoomTransportError("down") if at == "resolve" else None)
        await async_align_loom_serial(hass=hass, entry=entry)
        assert entry.unique_id == OLD
        assert _issue(hass, entry) is None


async def test_follow_checks_now_and_on_every_state_change(hass: HomeAssistant, list_ccus: AsyncMock) -> None:
    """A central re-created while Home Assistant runs is noticed on the next state change."""
    entry = _add_entry(hass)
    async_follow_loom_serial(hass=hass, entry=entry)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert entry.unique_id == OLD

    list_ccus.return_value = [_ccu("ccu", NEW)]
    async_dispatcher_send(hass, signal_central_state_changed(entry_id=entry.entry_id))
    await hass.async_block_till_done(wait_background_tasks=True)
    assert entry.unique_id == NEW


@pytest.mark.parametrize(
    ("unique_id", "expected"),
    [
        (f"{_D}_loom_old1_sysvar_x", f"{_D}_loom_new1_sysvar_x"),
        (f"{_D}_loom_old1_calculated_int0000001_1_x", f"{_D}_loom_new1_calculated_int0000001_1_x"),
        (f"{_D}_loom_old1_cux2801001_1_state", f"{_D}_loom_new1_cux2801001_1_state"),
        (f"{_D}_loom_event_group_keypress_old1_bidcos_rf_1", f"{_D}_loom_event_group_keypress_new1_bidcos_rf_1"),
        (f"{_D}_loom_event_group_keypress_vcu1234567_1", None),
        (f"{_D}_loom_vcu1234567_1_state", None),
        (f"{_D}_old1_sysvar_x", None),
        (f"{_D}_openccu-loom_alarm_1", None),
    ],
)
def test_reanchored_loom_unique_id(unique_id: str, expected: str | None) -> None:
    """Only keys that carry the old serial move."""
    assert reanchored_loom_unique_id(unique_id, old_suffix="old1", new_suffix="new1") == expected


async def test_follow_leaves_a_direct_ccu_entry_alone(hass: HomeAssistant, list_ccus: AsyncMock) -> None:
    """The direct-CCU backend has no daemon to ask."""
    entry = _add_entry(hass)
    hass.config_entries.async_update_entry(entry, data={**entry.data, CONF_BACKEND: BACKEND_CCU})
    async_follow_loom_serial(hass=hass, entry=entry)
    await hass.async_block_till_done(wait_background_tasks=True)
    entry.runtime_data.central.editor.resolve_central.assert_not_awaited()


async def test_setup_takes_over_the_new_serial_and_reloads(
    hass: HomeAssistant, list_ccus: AsyncMock, mock_config_entry_v2: MockConfigEntry, mock_control_unit: Any
) -> None:
    """Setting up a loom entry runs the check, and the entry comes up again on the new serial."""
    pytest_socket.enable_socket()
    list_ccus.return_value = [_ccu("ccu", NEW)]
    resolved: list[str] = []

    async def resolve(*, serial: str) -> str:
        resolved.append(serial)
        if serial != NEW:
            raise LoomEditorCentralUnresolvedError("no central")
        return "ccu"

    mock_control_unit.central.editor.resolve_central = resolve
    entry = mock_config_entry_v2
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(
        entry, data={**entry.data, CONF_BACKEND: BACKEND_LOOM}, unique_id=OLD, version=DomainConfigFlow.VERSION
    )
    with (
        patch("custom_components.homematicip_local.find_free_port", return_value=8765),
        patch(
            "custom_components.homematicip_local.control_unit.ControlConfig.create_control_unit",
            return_value=mock_control_unit,
        ) as create,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done(wait_background_tasks=True)

    assert entry.unique_id == NEW
    assert entry.state is ConfigEntryState.LOADED
    assert create.call_count == 2
    assert resolved == [OLD, NEW]
