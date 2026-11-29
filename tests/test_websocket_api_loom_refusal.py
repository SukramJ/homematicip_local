"""The panel's own device commands on an openccu-loom entry."""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.homematicip_local.const import (
    BACKEND_CCU,
    BACKEND_LOOM,
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    DOMAIN,
)
from custom_components.homematicip_local.websocket_api import (
    LIT_DEVICE_COMMAND_ON_LOOM,
    _lit_device_command,
    async_register_websocket_commands,
)
from homeassistant.components.websocket_api.const import DOMAIN as WS_DOMAIN
from homeassistant.core import HomeAssistant

ENTRY_ID = "entry-1"

# The commands only the panel's Lit device views send (device detail, channel
# configuration, change history, device links, link configuration, add link,
# device schedule). On a loom entry those views are replaced by the daemon's
# editor, so the commands answer `not_supported` there. A new device command
# is decided here, one way or the other.
LIT_DEVICE_COMMANDS = frozenset(
    f"homematicip_local/config/{name}"
    for name in (
        "add_link",
        "clear_change_history",
        "determine_parameter",
        "export_paramset",
        "get_change_history",
        "get_form_schema",
        "get_link_form_schema",
        "get_link_profiles",
        "get_linkable_channels",
        "import_paramset",
        "list_device_links",
        "list_schedule_devices",
        "put_link_paramset",
        "put_paramset",
        "remove_link",
        "session_discard",
        "session_open",
        "session_redo",
        "session_save",
        "session_set",
        "session_undo",
        "test_link_profile",
    )
)

# Commands no frontend sent; removed rather than kept as unused surface.
REMOVED_COMMANDS = frozenset(
    {
        "homematicip_local/ccu/get_hub_data",
        "homematicip_local/ccu/reload_device_config",
        "homematicip_local/config/copy_paramset",
        "homematicip_local/config/get_link_paramset",
        "homematicip_local/config/get_master_profiles",
        "homematicip_local/config/get_paramset",
    }
)


def _add_entry(hass: HomeAssistant, *, backend: str) -> Mock:
    """Add an entry of ``backend`` and return its control unit."""
    control = Mock()
    entry = MockConfigEntry(
        domain=DOMAIN,
        entry_id=ENTRY_ID,
        data={CONF_BACKEND: backend, "instance_name": "test", CONF_ADVANCED_CONFIG: {}},
    )
    entry.add_to_hass(hass)
    entry.runtime_data = control
    return control


@pytest.fixture
def handlers(hass: HomeAssistant) -> dict[str, tuple[Any, Any]]:
    """Register the integration's commands and return HA's handler table."""
    async_register_websocket_commands(hass)
    table: dict[str, tuple[Any, Any]] = hass.data[WS_DOMAIN]
    return table


class TestLitDeviceCommandsOnLoom:
    """A loom entry refuses the Lit device commands before they touch the backend."""

    def test_a_ccu_entry_reaches_the_handler(self, hass: HomeAssistant) -> None:
        _add_entry(hass, backend=BACKEND_CCU)
        calls: list[dict[str, Any]] = []
        handler = _lit_device_command(lambda _hass, _connection, msg: calls.append(msg))
        connection = Mock()
        msg = {"id": 1, "type": "homematicip_local/config/put_paramset", "entry_id": ENTRY_ID}

        handler(hass, connection, msg)

        assert calls == [msg]
        connection.send_error.assert_not_called()

    def test_commands_without_a_frontend_caller_are_gone(self, handlers: dict[str, tuple[Any, Any]]) -> None:
        assert REMOVED_COMMANDS.isdisjoint(handlers)

    def test_every_lit_device_command_is_refused_on_a_loom_entry(
        self, hass: HomeAssistant, handlers: dict[str, tuple[Any, Any]]
    ) -> None:
        control = _add_entry(hass, backend=BACKEND_LOOM)
        for command in sorted(LIT_DEVICE_COMMANDS):
            connection = Mock()
            handler, _ = handlers[command]
            handler(hass, connection, {"id": 7, "type": command, "entry_id": ENTRY_ID})
            connection.send_error.assert_called_once_with(7, "not_supported", LIT_DEVICE_COMMAND_ON_LOOM)
            connection.send_result.assert_not_called()
        assert control.mock_calls == []

    def test_the_refused_set_is_exactly_the_lit_device_commands(self, handlers: dict[str, tuple[Any, Any]]) -> None:
        refused = {
            command
            for command, (handler, _) in handlers.items()
            if command.startswith("homematicip_local/") and getattr(handler, "refused_on_loom", False)
        }
        assert refused == LIT_DEVICE_COMMANDS
