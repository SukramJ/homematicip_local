"""Permission helpers for granular non-admin access control."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from functools import wraps
from typing import Any, Final

from aiohomematic.const import Parameter
from aiohomematic.support import to_bool
from homeassistant.auth.models import User
from homeassistant.components.websocket_api.connection import ActiveConnection
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import Unauthorized
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .support import get_device_address_from_identifiers

SCOPE_SCHEDULE_EDIT: Final = "schedule_edit"
SCOPE_DEVICE_CONFIG: Final = "device_config"
SCOPE_DEVICE_LINKS: Final = "device_links"
SCOPE_SYSTEM_ADMIN: Final = "system_admin"

ALL_SCOPES: Final[list[str]] = [
    SCOPE_SCHEDULE_EDIT,
    SCOPE_DEVICE_CONFIG,
    SCOPE_DEVICE_LINKS,
    SCOPE_SYSTEM_ADMIN,
]

CONF_NON_ADMIN_PERMISSIONS: Final = "non_admin_permissions"

# Data points that grant somebody access to the home.
ACCESS_RIGHT_PARAMETERS: Final[frozenset[str]] = frozenset({"ACCESS_AUTHORIZATION", "PERMISSION_STATE"})
# Channel types whose switch grants or revokes the access of one user. The same two
# types select the access permission profile of aiohomematic and of openccu-loom.
_ACCESS_RIGHT_CHANNEL_TYPES: Final[frozenset[str]] = frozenset({"ACCESS_RECEIVER", "ACCESS_TRANSCEIVER"})

_COMBINED_PARAMETER: Final = "COMBINED_PARAMETER"
_LOCK_TARGET_LEVEL: Final = "LOCK_TARGET_LEVEL"
_DOOR_COMMAND: Final = "DOOR_COMMAND"

# VALUES parameters that change how a device is set up instead of operating it.
_CONFIGURATION_PARAMETERS: Final[frozenset[str]] = ACCESS_RIGHT_PARAMETERS | {
    "CODE_COMMAND",
    "CODE_ID",
    "ENTER_BOOTLOADER",
    "INSTALL_MODE",
}

# Value lists as the CCU describes them (recorded paramset descriptions). A lock without the
# teach-in functions ends after OPEN, the entries up to there are the same.
_LOCK_TARGET_LEVELS: Final = (
    "LOCKED",
    "UNLOCKED",
    "OPEN",
    "TEACH_IN_DRIVE_OPEN_DOOR_NEUTRAL_UNLOCKED",
    "TEACH_IN_DRIVE_OPEN_DOOR_NEUTRAL_VERTICAL",
    "TEACH_IN_DRIVE_OPEN_DOOR_NEUTRAL_HORIZONTAL",
    "LOAD_CALIBRATION_OPEN_DOOR",
)
_DOOR_COMMANDS: Final = ("NOP", "OPEN", "STOP", "CLOSE", "PARTIAL_OPEN")


def _option_name(*, value: Any, options: tuple[str, ...]) -> str | None:
    """Return the option a value selects by name or by index, None for anything else."""
    if isinstance(value, str) and (name := value.strip().upper()) in options:
        return name
    try:
        index = int(float(value))
    except OverflowError, TypeError, ValueError:
        return None
    return options[index] if 0 <= index < len(options) else None


def is_configuration_value(*, parameter: str, value: Any) -> bool:
    """
    Return whether writing this value sets a device up instead of operating it.

    Covers access rights, code learning, pairing, the bootloader and the teach-in
    functions of a door lock drive.
    """
    parameter = parameter.strip().upper()
    if parameter in _CONFIGURATION_PARAMETERS:
        return True
    if parameter == _LOCK_TARGET_LEVEL:
        # A value outside of the known options cannot be told apart from a teach-in function.
        option = _option_name(value=value, options=_LOCK_TARGET_LEVELS)
        return option is None or option.startswith("TEACH_IN_")
    if parameter == _COMBINED_PARAMETER:
        text = str(value).upper()
        return any(name in text for name in (*_CONFIGURATION_PARAMETERS, _LOCK_TARGET_LEVEL))
    return False


def is_configuration_paramset(*, values: Mapping[Any, Any]) -> bool:
    """Return whether one of the values sets a device up instead of operating it."""
    return any(is_configuration_value(parameter=str(parameter), value=value) for parameter, value in values.items())


def is_one_time_command(*, parameter: str, value: Any, channel_type: str | None = None) -> bool:
    """
    Return whether a value unlocks or opens a lock or a door, or presses a key.

    Sending such a command a second time after a lost answer opens or triggers again.
    """
    parameter = parameter.strip().upper()
    if parameter in ("OPEN", Parameter.PRESS) or parameter.startswith("PRESS_"):
        return True
    if parameter == _LOCK_TARGET_LEVEL:
        return _option_name(value=value, options=_LOCK_TARGET_LEVELS) != "LOCKED"
    if parameter == Parameter.STATE and channel_type == "KEYMATIC":
        # On means unlocked.
        return to_bool(value=value) if isinstance(value, str) else bool(value)
    if parameter == _DOOR_COMMAND:
        return _option_name(value=value, options=_DOOR_COMMANDS) not in ("NOP", "STOP", "CLOSE")
    return False


def is_lock_or_door_command(*, parameter: str, channel_type: str | None) -> bool:
    """Return whether a parameter moves a door lock or a garage door."""
    parameter = parameter.strip().upper()
    return parameter in ("OPEN", _LOCK_TARGET_LEVEL, _DOOR_COMMAND) or (
        parameter == Parameter.STATE and channel_type == "KEYMATIC"
    )


def is_access_right_data_point(data_point: Any) -> bool:
    """Return whether a switch data point grants or revokes somebody's access."""
    if getattr(data_point, "parameter", None) in ACCESS_RIGHT_PARAMETERS:
        return True
    # The switch that combines STATE with ACCESS_AUTHORIZATION has no parameter of its own.
    return (
        getattr(data_point, "parameter", None) is None
        and getattr(getattr(data_point, "channel", None), "type_name", None) in _ACCESS_RIGHT_CHANNEL_TYPES
    )


async def _async_get_limited_user(*, hass: HomeAssistant, user_id: str | None) -> User | None:
    """Return the user behind a call, None for a system call and for an administrator."""
    # System call (automation, script) — always permitted
    if user_id is None:
        return None
    if (user := await hass.auth.async_get_user(user_id)) is None:
        raise Unauthorized
    return None if user.is_admin or user.is_owner else user


async def async_require_admin(*, hass: HomeAssistant, context: Context | None) -> None:
    """Refuse a call of a user who is no administrator; automations pass."""
    if await _async_get_limited_user(hass=hass, user_id=context.user_id if context else None) is not None:
        raise Unauthorized(context=context)


async def async_check_device_access(
    *,
    hass: HomeAssistant,
    entry_id: str | None,
    device_address: str,
    user_id: str | None,
    policy: str,
) -> None:
    """
    Require the policy on at least one entity of a device.

    A device without entities is left to administrators and automations.
    """
    if (user := await _async_get_limited_user(hass=hass, user_id=user_id)) is None:
        return
    if entry_id is None:
        raise Unauthorized(user_id=user_id)
    device_registry = dr.async_get(hass)
    for entity in er.async_entries_for_config_entry(er.async_get(hass), entry_id):
        if (
            entity.device_id is not None
            and (device := device_registry.async_get(entity.device_id)) is not None
            and get_device_address_from_identifiers(identifiers=device.identifiers) == device_address
            and user.permissions.check_entity(entity.entity_id, policy)
        ):
            return
    raise Unauthorized(user_id=user_id, config_entry_id=entry_id, permission=policy)


def _check_user_scope(
    *,
    hass: HomeAssistant,
    user_is_admin: bool,
    user_is_owner: bool,
    entry_id: str,
    required_scope: str,
) -> None:
    """Check whether a user holds the required scope. Raise Unauthorized if not."""
    if user_is_admin or user_is_owner:
        return

    if required_scope == SCOPE_SYSTEM_ADMIN:
        raise Unauthorized

    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is None:
        raise Unauthorized

    allowed_scopes: list[str] = entry.options.get(CONF_NON_ADMIN_PERMISSIONS, [])
    if required_scope not in allowed_scopes:
        raise Unauthorized


async def check_service_permission(
    *,
    hass: HomeAssistant,
    entry_id: str | None,
    user_id: str | None,
    required_scope: str,
) -> None:
    """
    Check permission for a service call context.

    Without an entry only administrators and automations pass.
    """
    if (user := await _async_get_limited_user(hass=hass, user_id=user_id)) is None:
        return
    if entry_id is None:
        raise Unauthorized(user_id=user_id)

    _check_user_scope(
        hass=hass,
        user_is_admin=user.is_admin,
        user_is_owner=user.is_owner,
        entry_id=entry_id,
        required_scope=required_scope,
    )


def check_ws_permission(
    *,
    hass: HomeAssistant,
    entry_id: str,
    connection: ActiveConnection,
    required_scope: str,
) -> None:
    """Check permission for a WebSocket connection."""
    _check_user_scope(
        hass=hass,
        user_is_admin=connection.user.is_admin,
        user_is_owner=connection.user.is_owner,
        entry_id=entry_id,
        required_scope=required_scope,
    )


def require_scope(
    scope: str,
) -> Callable[
    [Callable[..., Any]],
    Callable[..., Any],
]:
    """
    Decorate a WebSocket handler to require a permission scope.

    This decorator must be synchronous (like HA's @require_admin) because
    the websocket dispatcher calls handlers synchronously. The actual async
    handler is invoked by @async_response further down the decorator chain.
    """

    def decorator(
        func: Callable[..., Any],
    ) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(
            hass: HomeAssistant,
            connection: ActiveConnection,
            msg: dict[str, Any],
        ) -> None:
            """Check scope before calling the handler."""
            try:
                check_ws_permission(
                    hass=hass,
                    entry_id=msg["entry_id"],
                    connection=connection,
                    required_scope=scope,
                )
            except Unauthorized:
                connection.send_error(msg["id"], "unauthorized", "Insufficient permissions")
                return
            func(hass, connection, msg)

        return wrapper

    return decorator
