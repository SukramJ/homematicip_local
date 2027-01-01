"""Config flow for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import asyncio
import contextlib
from copy import deepcopy
from dataclasses import dataclass
from enum import StrEnum
from ipaddress import ip_address
import logging
from pprint import pformat
import re
import ssl
import time
from typing import TYPE_CHECKING, Any, Final, cast
from urllib.parse import urlparse

import probatio as vol

from aiohomematic.backend_detection import BackendDetectionResult, DetectionConfig, detect_backend
from aiohomematic.const import (
    DEFAULT_ENABLE_PROGRAM_SCAN,
    DEFAULT_ENABLE_SYSVAR_SCAN,
    DEFAULT_JSON_RPC_PORT,
    DEFAULT_JSON_RPC_TLS_PORT,
    DEFAULT_OPTIONAL_SETTINGS,
    DEFAULT_PROGRAM_MARKERS,
    DEFAULT_SYSVAR_MARKERS,
    DEFAULT_TLS,
    DEFAULT_UN_IGNORES,
    DEFAULT_USE_GROUP_CHANNEL_FOR_COVER_STATE,
    DETECTION_PORT_BIDCOS_RF,
    DETECTION_PORT_BIDCOS_WIRED,
    DETECTION_PORT_HMIP_RF,
    DUMMY_SERIAL,
    DescriptionMarker,
    Interface,
    OptionalSettings,
    SystemInformation,
    get_interface_default_port,
    get_json_rpc_default_port,
    is_interface_default_port,
)
from aiohomematic.exceptions import AuthFailure, BaseHomematicException, NoConnectionException, ValidationException
from aiohomematic.support import get_tls_context, validate_host
from homeassistant.config_entries import (
    SOURCE_SSDP,
    SOURCE_ZEROCONF,
    ConfigEntry,
    ConfigEntryBaseFlow,
    ConfigEntryState,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PASSWORD, CONF_PATH, CONF_PORT, CONF_USERNAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
from homeassistant.helpers.service_info import ssdp
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import (
    BACKEND_CCU,
    BACKEND_LOOM,
    CCU_CREDENTIAL_KEYS,
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_BACKUP_PATH,
    CONF_CALLBACK_HOST,
    CONF_CALLBACK_PORT_XML_RPC,
    CONF_COMMAND_RETRY_MAX_ATTEMPTS,
    CONF_COMMAND_THROTTLE_INTERVAL,
    CONF_CUSTOM_PORT_CONFIG,
    CONF_CUSTOM_PORTS,
    CONF_DISABLE_CONFIG_PANEL,
    CONF_ENABLE_LIGHT_LAST_BRIGHTNESS,
    CONF_ENABLE_MQTT,
    CONF_ENABLE_PROGRAM_SCAN,
    CONF_ENABLE_SUB_DEVICES,
    CONF_ENABLE_SYSTEM_NOTIFICATIONS,
    CONF_ENABLE_SYSVAR_SCAN,
    CONF_INSTANCE_NAME,
    CONF_INTERFACE,
    CONF_JSON_PORT,
    CONF_LISTEN_ON_ALL_IP,
    CONF_LOOM_BOX,
    CONF_LOOM_BOX_TOKEN,
    CONF_LOOM_INSTANCE_ID,
    CONF_LOOM_PAIR,
    CONF_LOOM_PORT,
    CONF_LOOM_TOKEN,
    CONF_MQTT_PREFIX,
    CONF_NON_ADMIN_PERMISSIONS,
    CONF_OPTIONAL_SETTINGS,
    CONF_PROGRAM_MARKERS,
    CONF_SKIP_BACKEND_DETECTION,
    CONF_SYS_SCAN_INTERVAL,
    CONF_SYSVAR_MARKERS,
    CONF_TLS,
    CONF_UN_IGNORES,
    CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE,
    CONF_VERIFY_TLS,
    DEFAULT_BACKUP_PATH,
    DEFAULT_COMMAND_RETRY_MAX_ATTEMPTS,
    DEFAULT_COMMAND_THROTTLE_INTERVAL,
    DEFAULT_DISABLE_CONFIG_PANEL,
    DEFAULT_ENABLE_LIGHT_LAST_BRIGHTNESS,
    DEFAULT_ENABLE_MQTT,
    DEFAULT_ENABLE_SUB_DEVICES,
    DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS,
    DEFAULT_LISTEN_ON_ALL_IP,
    DEFAULT_LOOM_ENABLE_SUB_DEVICES,
    DEFAULT_MQTT_PREFIX,
    DEFAULT_SYS_SCAN_INTERVAL,
    DOMAIN,
    ENTRY_MINOR_VERSION,
    ENTRY_VERSION,
    LEGACY_LOOM_BOX_KEYS,
    LOOM_CREDENTIAL_KEYS,
)
from .control_unit import (
    ControlConfig,
    ControlUnit,
    get_tls_settings,
    is_loom_credential_refused,
    loom_box_kwargs,
    validate_config_and_get_system_information,
)
from .mqtt import async_get_mqtt_prefix_rival
from .support import InvalidConfig, get_free_instance_name, is_instance_name_used, plain_placeholders

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from openccu_loom_client import DiscoveredDaemon

# Step indicator constants for config flow
STEP_CENTRAL: Final = "1"
STEP_INTERFACE: Final = "2"
STEP_TLS_INTERFACES: Final = "2"
STEP_ADVANCED: Final = "3"
TOTAL_STEPS_BASIC: Final = "2"
TOTAL_STEPS_ADVANCED: Final = "3"

# Reconfigure flow steps
STEP_RECONFIGURE: Final = "1"
STEP_RECONFIGURE_TLS: Final = "2"
TOTAL_STEPS_RECONFIGURE: Final = "2"

# Reauth flow steps
STEP_REAUTH: Final = "1"
TOTAL_STEPS_REAUTH: Final = "1"

_LOGGER = logging.getLogger(__name__)

# Backend detection timeout (seconds)
BACKEND_DETECTION_TIMEOUT: Final = 20.0

# Interface enable/disable config keys
CONF_BIDCOS_RF_PORT: Final = "bidcos_rf_port"
CONF_BIDCOS_WIRED_PORT: Final = "bidcos_wired_port"
CONF_ENABLE_BIDCOS_RF: Final = "bidcos_rf_enabled"
CONF_ENABLE_BIDCOS_WIRED: Final = "bidcos_wired_enabled"
CONF_ENABLE_CCU_JACK: Final = "ccu_jack_enabled"
CONF_ENABLE_CUXD: Final = "cuxd_enabled"
CONF_ENABLE_HMIP_RF: Final = "hmip_rf_enabled"
CONF_ENABLE_VIRTUAL_DEVICES: Final = "virtual_devices_enabled"
CONF_HMIP_RF_PORT: Final = "hmip_rf_port"
CONF_VIRTUAL_DEVICES_PATH: Final = "virtual_devices_path"
CONF_VIRTUAL_DEVICES_PORT: Final = "virtual_devices_port"
CONF_RESET_PORT_DEFAULTS: Final = "reset_port_defaults"

# VirtualDevices path constant
IF_VIRTUAL_DEVICES_PATH: Final = "/groups"
TEXT_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.TEXT))
PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))
BOOLEAN_SELECTOR = BooleanSelector()

# User-facing backend labels for the {backend} placeholder in flow_title.
# The loom label carries the Beta marker so the discovery card shows it before
# the user opens the flow. No parentheses — flow_title already brackets it.
TITLE_BACKEND_CCU: Final = "aiohomematic"
TITLE_BACKEND_LOOM: Final = "openccu-loom Beta"

# openccu-loom mDNS discovery
ZEROCONF_TYPE = "_openccu-loom._tcp.local."
DEFAULT_LOOM_BASE_PATH = "/api/v1"
CONF_LOOM_BASE_PATH = "loom_base_path"  # internal discovery-state key (not persisted)
# Internal discovery-state keys for the daemon's mDNS self-description (not
# persisted): its deployment kind and login-path names. Only set when the
# record carries them — a daemon older than 0.86 sends none.
CONF_LOOM_DEPLOY = "loom_deploy"
CONF_LOOM_LOGIN_PATHS = "loom_login_paths"
# Upper bound of one unauthenticated loom probe. On an openccu-lite box the
# daemon's port drops packets, and the client's own request timeout (30 s)
# would hold the setup form that long per probe.
LOOM_PROBE_TIMEOUT_SECONDS: Final = 5.0
# Confirmation in the credentials forms that a daemon is used without TLS (not persisted).
CONF_LOOM_ALLOW_UNENCRYPTED: Final = "allow_unencrypted"
# An announced base path is put behind the daemon's host and port, so only what
# cannot change these is accepted.
_LOOM_BASE_PATH_SHAPE: Final = re.compile(r"/[A-Za-z0-9._~/-]*")
# Announcements come from anybody in the network. Assumption: nobody runs more
# undiscovered systems than this at a time.
MAX_DISCOVERY_FLOWS: Final = 10
# Upper bound of one TLS handshake with a CCU. The handshakes run at once, and the
# detection that follows is bound to 15 s; both fit into BACKEND_DETECTION_TIMEOUT.
CCU_TLS_PROBE_TIMEOUT_SECONDS: Final = 4.0
CONF_LOOM_CCU = "serial"  # CCU-selection form field
CONF_LOOM_DAEMON = "daemon"  # daemon-selection form field (active browse)
LOOM_MANUAL_DAEMON = "manual"  # sentinel select value for manual entry
LOOM_BROWSE_SECONDS = 3.0  # active mDNS browse window in the user-initiated flow
PORT_SELECTOR = vol.All(
    NumberSelector(NumberSelectorConfig(mode=NumberSelectorMode.BOX, min=1, max=65535)),
    vol.Coerce(int),
)
PORT_SELECTOR_OPTIONAL = vol.All(
    NumberSelector(NumberSelectorConfig(mode=NumberSelectorMode.BOX, min=0, max=65535)),
    vol.Coerce(int),
)
SCAN_INTERVAL_SELECTOR = vol.All(
    NumberSelector(NumberSelectorConfig(mode=NumberSelectorMode.BOX, min=5, step="any", unit_of_measurement="sec")),
    vol.Coerce(int),
)
COMMAND_RETRY_MAX_ATTEMPTS_SELECTOR = vol.All(
    NumberSelector(NumberSelectorConfig(mode=NumberSelectorMode.BOX, min=0, max=10, step=1)),
    vol.Coerce(int),
)
COMMAND_THROTTLE_INTERVAL_SELECTOR = vol.All(
    NumberSelector(
        NumberSelectorConfig(mode=NumberSelectorMode.BOX, min=0.0, max=5.0, step=0.1, unit_of_measurement="sec")
    ),
    vol.Coerce(float),
)


def _password_field(*, data: ConfigType) -> vol.Marker:
    """
    Return the form field of the CCU password.

    A form never carries a stored password to the browser. Left empty, the
    password in ``data`` stays; the field is required while there is none.
    """
    return vol.Optional(CONF_PASSWORD) if data.get(CONF_PASSWORD) else vol.Required(CONF_PASSWORD)


def get_domain_schema(data: ConfigType) -> vol.Schema:
    """Return the central/connection schema (callback settings are in advanced step)."""
    return vol.Schema(
        {
            vol.Required(CONF_INSTANCE_NAME, default=data.get(CONF_INSTANCE_NAME) or vol.UNDEFINED): TEXT_SELECTOR,
            vol.Required(CONF_HOST, default=data.get(CONF_HOST)): TEXT_SELECTOR,
            vol.Required(CONF_USERNAME, default=data.get(CONF_USERNAME)): TEXT_SELECTOR,
            _password_field(data=data): PASSWORD_SELECTOR,
            vol.Optional(
                CONF_SKIP_BACKEND_DETECTION, default=data.get(CONF_SKIP_BACKEND_DETECTION, False)
            ): BOOLEAN_SELECTOR,
        }
    )


def _loom_box_schema_fields(*, data: ConfigType) -> dict[vol.Marker, Any]:
    """Return the openccu-lite box fields shared by the loom setup forms.

    Switching the box on routes the connection through the box's web server.
    The box token that opens the box's gate is either pasted — one created on
    the box's token page with the add-on's scope — or, left empty, obtained by
    pairing with the box.
    """
    return {
        vol.Required(CONF_LOOM_BOX, default=bool(data.get(CONF_LOOM_BOX) or data.get(CONF_LOOM_BOX_TOKEN))): (
            BOOLEAN_SELECTOR
        ),
        vol.Optional(CONF_LOOM_BOX_TOKEN, default=""): PASSWORD_SELECTOR,
    }


class LoomLoginMode(StrEnum):
    """Represents how a loom setup form lets the user sign in."""

    #: The daemon sits behind an openccu-lite box: the box token is the only credential.
    BOX = "box"
    #: The daemon described itself: exactly the daemon login paths it offers.
    DIRECT = "direct"
    #: The daemon did not describe itself (older than 0.86): every credential field.
    LEGACY = "legacy"


@dataclass(frozen=True, slots=True, kw_only=True)
class LoomLoginOffer:
    """Represents the credential fields a loom setup form offers."""

    mode: LoomLoginMode
    daemon_token: bool = False
    daemon_pairing: bool = False

    @property
    def can_authenticate(self) -> bool:
        """Return whether the offer leaves the integration a way to sign in."""
        return self.mode is not LoomLoginMode.DIRECT or self.daemon_token or self.daemon_pairing


# Login-path names (the short form of the daemon's ``auth.<name>.v1``
# capability tokens) this integration can sign in with, and the deployment
# kind of a daemon running on an openccu-lite box.
LOOM_LOGIN_BEARER: Final = "bearer"
LOOM_LOGIN_PAIRING: Final = "pairing"
LOOM_LOGIN_OCCULITE_TOKEN: Final = "occulite_token"  # noqa: S105 # nosec B105 - login-path name, not a secret
LOOM_DEPLOY_LITE_ADDON: Final = "lite-addon"


def loom_login_offer(*, deployment_kind: str | None, login_paths: frozenset[str], box_gate: bool) -> LoomLoginOffer:
    """
    Return which credential fields a loom setup form offers for what the daemon said.

    Args:
        deployment_kind: The daemon's ``deployment.kind``; ``None`` when it sent none.
        login_paths: The short names of the daemon's login paths.
        box_gate: Whether an openccu-lite box's gate answered instead of the daemon.

    Returns:
        Box only behind a box gate or on a ``lite-addon``; the daemon's own
        token and pairing paths for a daemon that described itself; every
        field for one that did not. An unknown deployment kind is not a box.
    """
    if box_gate or deployment_kind == LOOM_DEPLOY_LITE_ADDON:
        return LoomLoginOffer(mode=LoomLoginMode.BOX)
    described = deployment_kind is not None or bool(
        login_paths & {LOOM_LOGIN_BEARER, LOOM_LOGIN_PAIRING, LOOM_LOGIN_OCCULITE_TOKEN}
    )
    if not described:
        return LoomLoginOffer(mode=LoomLoginMode.LEGACY, daemon_token=True, daemon_pairing=True)
    return LoomLoginOffer(
        mode=LoomLoginMode.DIRECT,
        daemon_token=LOOM_LOGIN_BEARER in login_paths,
        daemon_pairing=LOOM_LOGIN_PAIRING in login_paths,
    )


def _loom_credential_fields(*, offer: LoomLoginOffer, data: ConfigType) -> dict[vol.Marker, Any]:
    """Return the credential fields a loom setup form shows for ``offer``.

    Box only is the box token alone — box mode is implied, and an empty token
    starts the box pairing. A self-describing daemon gets exactly its token
    and pairing paths; a daemon older than 0.86 every field incl. the box
    switch. Without TLS the user confirms first that the credential goes over
    an unencrypted connection.
    """
    fields: dict[vol.Marker, Any] = {}
    if not data.get(CONF_TLS, True) and offer.can_authenticate:
        fields[vol.Required(CONF_LOOM_ALLOW_UNENCRYPTED, default=bool(data.get(CONF_LOOM_ALLOW_UNENCRYPTED)))] = (
            BOOLEAN_SELECTOR
        )
    if offer.mode is LoomLoginMode.BOX:
        fields[vol.Optional(CONF_LOOM_BOX_TOKEN, default="")] = PASSWORD_SELECTOR
        return fields
    if offer.daemon_token:
        fields[vol.Optional(CONF_LOOM_TOKEN, default="")] = PASSWORD_SELECTOR
    if offer.daemon_pairing:
        fields[vol.Required(CONF_LOOM_PAIR, default=False)] = BOOLEAN_SELECTOR
    if offer.mode is LoomLoginMode.LEGACY:
        fields.update(_loom_box_schema_fields(data=data))
    return fields


def _loom_box_selected(*, user_input: ConfigType, offer: LoomLoginOffer) -> bool:
    """Return whether a submitted loom credentials form connects through an openccu-lite box."""
    if offer.mode is LoomLoginMode.BOX:
        return True
    return offer.mode is LoomLoginMode.LEGACY and bool(user_input.get(CONF_LOOM_BOX))


def _loom_box_data(*, user_input: ConfigType, offer: LoomLoginOffer) -> dict[str, str]:
    """Return the box token a loom setup form carries as entry data.

    Empty for a direct daemon connection, and for box mode when no token was
    pasted and the box pairing has not delivered one yet — the pairing
    re-enters the form step with the token added, the way the daemon pairing
    re-enters it with a daemon token.
    """
    if _loom_box_selected(user_input=user_input, offer=offer) and (token := user_input.get(CONF_LOOM_BOX_TOKEN)):
        return {CONF_LOOM_BOX_TOKEN: token}
    return {}


def _loom_form_error(*, user_input: ConfigType, offer: LoomLoginOffer, tls: bool) -> str | None:
    """Return the error of a submitted loom credentials form, or ``None``.

    Without TLS nothing is sent before the user confirmed it.

    Behind the box the box token is the only credential: it occupies the one
    header the box's gate reads, and the daemon signs the request in with it.
    A daemon token beside it could not be sent, so it is refused rather than
    silently dropped; the daemon pairing is simply not used in box mode.
    """
    if not tls and not user_input.get(CONF_LOOM_ALLOW_UNENCRYPTED):
        return "loom_unencrypted"
    if _loom_box_selected(user_input=user_input, offer=offer) and user_input.get(CONF_LOOM_TOKEN):
        return "loom_box_daemon_token"
    return None


def get_loom_schema(data: ConfigType) -> vol.Schema:
    """Return the openccu-loom daemon connection schema of the manual setup.

    The daemon owns interfaces, callback ports and CCU credentials, so the
    user only supplies the daemon endpoint and the sub-device toggle
    (enabled by default on the loom backend). The credentials follow on
    their own step, once the daemon has said which sign-in it offers.
    """
    return vol.Schema(
        {
            vol.Required(CONF_INSTANCE_NAME, default=data.get(CONF_INSTANCE_NAME) or vol.UNDEFINED): TEXT_SELECTOR,
            vol.Required(CONF_HOST, default=data.get(CONF_HOST)): TEXT_SELECTOR,
            vol.Optional(CONF_LOOM_PORT, default=data.get(CONF_LOOM_PORT, vol.UNDEFINED)): PORT_SELECTOR_OPTIONAL,
            vol.Required(CONF_TLS, default=data.get(CONF_TLS, True)): BOOLEAN_SELECTOR,
            vol.Required(CONF_VERIFY_TLS, default=data.get(CONF_VERIFY_TLS, True)): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_ENABLE_SUB_DEVICES,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_ENABLE_SUB_DEVICES, DEFAULT_LOOM_ENABLE_SUB_DEVICES
                ),
            ): BOOLEAN_SELECTOR,
        }
    )


def get_options_schema(data: ConfigType) -> vol.Schema:
    """Return the options schema (callback settings are in advanced_settings step)."""
    return vol.Schema(
        {
            vol.Required(CONF_HOST, default=data.get(CONF_HOST)): TEXT_SELECTOR,
            vol.Required(CONF_USERNAME, default=data.get(CONF_USERNAME)): TEXT_SELECTOR,
            _password_field(data=data): PASSWORD_SELECTOR,
        }
    )


def get_loom_options_schema(data: ConfigType) -> vol.Schema:
    """Return the openccu-loom daemon connection schema for the options flow.

    The connection fields of :func:`get_loom_schema` without the (fixed)
    instance name, plus the entry's own credential: the box token for an
    entry that reaches the daemon through an openccu-lite box, the daemon
    token otherwise. The field starts empty, and left empty the stored
    credential stays. Switching between the two is not done here.
    """
    if _is_loom_box_entry(data=data):
        credential: dict[vol.Marker, Any] = {vol.Optional(CONF_LOOM_BOX_TOKEN, default=""): PASSWORD_SELECTOR}
    else:
        credential = {vol.Optional(CONF_LOOM_TOKEN, default=""): PASSWORD_SELECTOR}
    return vol.Schema(
        {
            vol.Required(CONF_HOST, default=data.get(CONF_HOST)): TEXT_SELECTOR,
            vol.Optional(CONF_LOOM_PORT, default=data.get(CONF_LOOM_PORT, vol.UNDEFINED)): PORT_SELECTOR_OPTIONAL,
            vol.Required(CONF_TLS, default=data.get(CONF_TLS, True)): BOOLEAN_SELECTOR,
            vol.Required(CONF_VERIFY_TLS, default=data.get(CONF_VERIFY_TLS, True)): BOOLEAN_SELECTOR,
            **credential,
        }
    )


def get_loom_credentials_schema(*, data: ConfigType, offer: LoomLoginOffer) -> vol.Schema:
    """Return the credentials schema of the manual loom setup for what the daemon offers."""
    return vol.Schema(_loom_credential_fields(offer=offer, data=data))


def get_loom_token_schema(*, data: ConfigType, offer: LoomLoginOffer) -> vol.Schema:
    """Return the schema for a discovered openccu-loom daemon.

    Host / port / TLS come from the mDNS advertisement, so the user only
    supplies the credential the daemon offers and the sub-device toggle
    (enabled by default on the loom backend).
    """
    return vol.Schema(
        {
            **_loom_credential_fields(offer=offer, data=data),
            vol.Required(CONF_ENABLE_SUB_DEVICES, default=DEFAULT_LOOM_ENABLE_SUB_DEVICES): BOOLEAN_SELECTOR,
        }
    )


class _NeverRaised(Exception):
    """Placeholder type so an `except` clause can be written unconditionally."""


def _loom_incompatible_version_error() -> type[Exception]:
    """
    Return the loom client's incompatible-version error, or an unraisable stand-in.

    Imported lazily like every other `openccu_loom_client` reference in this
    integration, and degraded to a type nothing raises when the package is
    absent — the `except` clause then simply never matches, which is the
    correct behaviour on a backend that has no daemon.

    Deliberately duplicated from ``__init__.py`` rather than imported from it:
    the config flow is loaded to render a form and must not pull in the entry
    module to do so.
    """
    try:
        from openccu_loom_client import LoomIncompatibleVersionError  # noqa: PLC0415
    except ImportError:
        return _NeverRaised
    return cast("type[Exception]", LoomIncompatibleVersionError)


class InstanceNameInUse(Exception):
    """Another entry uses the instance name."""


class MqttPrefixInUse(Exception):
    """Another entry listens on the MQTT prefix; the argument is its title."""


class LoomCertificateError(Exception):
    """The daemon answers over HTTPS with a certificate Home Assistant does not trust."""


def _is_certificate_error(exc: BaseException) -> bool:
    """Return whether a rejected certificate caused the loom client's error."""
    cause: BaseException | None = exc
    while cause is not None:
        if isinstance(cause, ssl.SSLCertVerificationError):
            return True
        cause = cause.__cause__
    return False


def _import_loom_list_ccus() -> Any:
    """Import the loom CCU-listing helper (blocking pydantic submodule import)."""
    from openccu_loom_client.compat.aiohomematic.central import list_ccus  # noqa: PLC0415

    return list_ccus


async def _async_loom_list_ccus(
    hass: HomeAssistant,
    *,
    host: str,
    port: int | None,
    tls: bool,
    verify_tls: bool,
    token: str | None,
    base_path: str | None,
    box: ConfigType | None = None,
) -> list[dict[str, Any]]:
    """Return a daemon's CCUs for the CCU-selection step and the daemon check of reauth, reconfigure and options.

    Surfaces the loom client's connection failures as the aiohomematic
    exceptions the config flow already maps (``AuthFailure`` → invalid_auth,
    ``NoConnectionException`` → cannot_connect). ``box`` carries the
    openccu-lite box token as entry data; when set, the listing goes
    through the box's web server.
    """
    list_ccus = await hass.async_add_import_executor_job(_import_loom_list_ccus)
    try:
        result: list[dict[str, Any]] = await list_ccus(
            host=host,
            port=port,
            tls=tls,
            verify_tls=verify_tls,
            token=token,
            base_path=base_path,
            **loom_box_kwargs(data=box or {}),
        )
    except Exception as exc:  # normalise loom-client errors to aiohomematic ones
        # The daemon (401/403) or the box gate refusing the token.
        if is_loom_credential_refused(exc):
            raise AuthFailure(str(exc)) from exc
        # Not a connection failure, and mapping it to one sends the user off to
        # debug their network for a mismatch no network change can fix. It
        # reaches the flow steps as itself and gets its own error key there.
        if isinstance(exc, _loom_incompatible_version_error()):
            raise
        raise NoConnectionException(str(exc)) from exc
    return result


async def _async_probe_loom_offer(
    *, host: str, port: int | None, tls: bool, verify_tls: bool, base_path: str
) -> LoomLoginOffer:
    """
    Ask a daemon without a credential what it is and return the login offer its answer yields.

    One unauthenticated ``GET <base_path>/info``, bounded by
    :data:`LOOM_PROBE_TIMEOUT_SECONDS`. An openccu-lite box's gate answering
    instead means box only. Raises the loom client's ``BaseLoomException``
    subclasses when nothing usable answered in time — a probe that runs out
    of time raises ``LoomTransportError``, as an unreachable daemon does.
    """
    from openccu_loom_client import LoomTransportError, ProbeOutcome, probe_daemon  # noqa: PLC0415

    try:
        async with asyncio.timeout(LOOM_PROBE_TIMEOUT_SECONDS):
            probe = await probe_daemon(host=host, port=port, tls=tls, verify_tls=verify_tls, base_path=base_path)
    except TimeoutError as exc:
        msg = f"probe of {host}{base_path} got no answer within {LOOM_PROBE_TIMEOUT_SECONDS} s"
        raise LoomTransportError(msg) from exc
    if probe.reached is ProbeOutcome.BOX_GATE:
        return loom_login_offer(deployment_kind=None, login_paths=frozenset(), box_gate=True)
    return loom_login_offer(deployment_kind=probe.deployment_kind, login_paths=probe.login_paths, box_gate=False)


async def _async_probe_loom_offer_tls_first(
    *, host: str, port_for: Callable[[bool], int | None], tls_required: bool, verify_tls: bool, base_path: str
) -> tuple[LoomLoginOffer, bool]:
    """
    Probe over HTTPS first and fall back to plain HTTP; return the offer and whether TLS answered.

    ``port_for`` maps the scheme to the port to ask: a daemon keeps its port
    for both, an openccu-lite box's web server moves between 443 and 80. A
    daemon that announces TLS, or a user who asked for it, is never probed in
    plain: ``tls_required`` turns the fallback off. The certificate check
    stays as ``verify_tls`` has it — the probe is never repeated without it.
    A certificate it rejects raises :class:`LoomCertificateError`: HTTPS did
    answer, so plain HTTP is not tried.
    """
    from openccu_loom_client.exceptions import BaseLoomException  # noqa: PLC0415

    try:
        offer = await _async_probe_loom_offer(
            host=host, port=port_for(True), tls=True, verify_tls=verify_tls, base_path=base_path
        )
    except BaseLoomException as exc:
        if _is_certificate_error(exc):
            raise LoomCertificateError(host) from exc
        if tls_required:
            raise
        _LOGGER.debug("Loom probe of %s over HTTPS failed, trying HTTP: %s", host, exc)
    else:
        return offer, True
    offer = await _async_probe_loom_offer(
        host=host, port=port_for(False), tls=False, verify_tls=verify_tls, base_path=base_path
    )
    return offer, False


def _loom_box_probe_base_path() -> str:
    """Return the daemon's API base path behind an openccu-lite box's ingress (``/addons/loom/api/v1``)."""
    from openccu_loom_client.config import DEFAULT_BASE_PATH, DEFAULT_BOX_INGRESS_PATH_PREFIX  # noqa: PLC0415

    return f"{DEFAULT_BOX_INGRESS_PATH_PREFIX}{DEFAULT_BASE_PATH}"


def _loom_address(*, data: ConfigType, offer: LoomLoginOffer) -> str:
    """Return the address the credential of a loom setup form is sent to, scheme and port included."""
    from openccu_loom_client.config import DEFAULT_HTTP_PORT, DEFAULT_HTTPS_PORT  # noqa: PLC0415

    tls = data.get(CONF_TLS, True)
    port = (
        _loom_box_probe_port(tls=tls)
        if offer.mode is LoomLoginMode.BOX
        else data.get(CONF_LOOM_PORT) or (DEFAULT_HTTPS_PORT if tls else DEFAULT_HTTP_PORT)
    )
    return f"{'https' if tls else 'http'}://{data.get(CONF_HOST, '')}:{port}"


def _loom_box_probe_port(*, tls: bool) -> int:
    """Return the port of an openccu-lite box's web server for the TLS flag (443 / 80).

    The probe's own default is the daemon's port, which on a box is closed.
    """
    from openccu_loom_client.config import DEFAULT_BOX_HTTP_PORT, DEFAULT_BOX_HTTPS_PORT  # noqa: PLC0415

    return DEFAULT_BOX_HTTPS_PORT if tls else DEFAULT_BOX_HTTP_PORT


def _announced_instance_id(*, txt_id: str | None) -> str | None:
    """Return the installation id an openccu-loom daemon announces (TXT ``id``), or None.

    The loom client's TXT parser reads the key (first occurrence decides,
    RFC 6763 section 6.4); a value that is not 32 lower-case hex digits
    counts as absent here.
    """
    return txt_id if txt_id is not None and _INSTANCE_ID_SHAPE.fullmatch(txt_id) else None


_INSTANCE_ID_SHAPE: Final = re.compile(r"[0-9a-f]{32}")


def _loom_txt_hint(*, txt: DiscoveredDaemon) -> dict[str, Any]:
    """Return the discovery-state keys a daemon's mDNS TXT record contributes beyond the endpoint.

    The record's self-description — deployment kind and login paths — is a
    hint for the credentials form until the daemon's own answer replaces it.
    Keys stay absent when the record does not carry them, as on a daemon
    older than 0.86.
    """
    hint: dict[str, Any] = {}
    if txt.deploy is not None:
        hint[CONF_LOOM_DEPLOY] = txt.deploy
    if txt.login_paths:
        hint[CONF_LOOM_LOGIN_PATHS] = txt.login_paths
    return hint


def _loom_discovery_data(*, host: str, port: int, name: str, properties: Mapping[str, Any]) -> dict[str, Any] | None:
    """
    Return the discovery state of an announced daemon, or None when the record cannot be used.

    A record is not authenticated. A loopback address and a base path that
    would lead the request to another host are refused.
    """
    from openccu_loom_client import parse_txt_record  # noqa: PLC0415

    txt = parse_txt_record(properties=dict(properties))
    # The client may leave out a path it cannot use; the record is refused then, too.
    base_path = txt.path or properties.get("path") or DEFAULT_LOOM_BASE_PATH
    if _is_loopback(host=host) or not _LOOM_BASE_PATH_SHAPE.fullmatch(base_path):
        return None
    return {
        CONF_HOST: host,
        CONF_LOOM_PORT: port,
        # ``tls=1`` means the daemon terminates TLS on the announced port and
        # is binding. ``tls=0`` says nothing about the hop Home Assistant will
        # use — on an openccu-lite box that is the box's web server, which may
        # serve HTTPS — so the login-offer probe tries HTTPS first.
        CONF_TLS: str(properties.get("tls", "0")).lower() not in ("0", "", "false"),
        CONF_LOOM_BASE_PATH: base_path,
        CONF_INSTANCE_NAME: txt.instance or name.removesuffix(f".{ZEROCONF_TYPE}"),
        **_loom_txt_hint(txt=txt),
    }


def _is_loopback(*, host: str) -> bool:
    """Return whether the host is a loopback address."""
    try:
        return ip_address(host).is_loopback
    except ValueError:
        return False


def _loom_daemon_key(daemon: dict[str, Any]) -> str:
    """Return the select-option key identifying a discovered daemon."""
    return f"{daemon[CONF_HOST]}:{daemon[CONF_LOOM_PORT]}"


async def _async_browse_loom_daemons(hass: HomeAssistant) -> list[dict[str, Any]]:  # pragma: no cover - live mDNS
    """Browse the LAN for openccu-loom daemons (short window).

    Returns one discovery-state dict per daemon (host / port / tls /
    base_path / instance, plus the record's self-description when it
    carries one) — the same shape :meth:`async_step_zeroconf` builds — so
    the daemon-selection step can route straight into the shared token /
    CCU-selection steps. Live mDNS, hence not unit-tested.
    """
    from zeroconf import ServiceStateChange  # noqa: PLC0415
    from zeroconf.asyncio import AsyncServiceBrowser, AsyncServiceInfo  # noqa: PLC0415

    from homeassistant.components import zeroconf as ha_zeroconf  # noqa: PLC0415

    aiozc = await ha_zeroconf.async_get_async_instance(hass)
    names: set[str] = set()

    # zeroconf fires state changes with keyword arguments only
    # (zeroconf=, service_type=, name=, state_change=), so the parameter
    # names are part of the contract — renaming them breaks the callback.
    @callback
    def _on_change(zeroconf: Any, service_type: str, name: str, state_change: Any) -> None:
        if state_change is not ServiceStateChange.Removed:
            names.add(name)

    browser = AsyncServiceBrowser(aiozc.zeroconf, ZEROCONF_TYPE, handlers=[_on_change])
    try:
        await asyncio.sleep(LOOM_BROWSE_SECONDS)
    finally:
        await browser.async_cancel()

    daemons: list[dict[str, Any]] = []
    for name in names:
        info = AsyncServiceInfo(ZEROCONF_TYPE, name)
        if not await info.async_request(aiozc.zeroconf, 3000):
            continue
        host = next((str(ip) for ip in info.parsed_addresses()), None)
        if not host or not info.port:
            continue
        props = {
            key.decode(): (value.decode() if isinstance(value, bytes) else value)
            for key, value in (info.properties or {}).items()
            if isinstance(key, bytes)
        }
        if (daemon := _loom_discovery_data(host=host, port=info.port, name=name, properties=props)) is not None:
            daemons.append(daemon)
    return daemons


def get_reconfigure_schema(data: ConfigType) -> vol.Schema:
    """Return the reconfigure schema with only connection settings (TLS on next step)."""
    return vol.Schema(
        {
            vol.Required(CONF_HOST, default=data.get(CONF_HOST)): TEXT_SELECTOR,
            vol.Required(CONF_USERNAME, default=data.get(CONF_USERNAME)): TEXT_SELECTOR,
            _password_field(data=data): PASSWORD_SELECTOR,
        }
    )


def get_reauth_schema(data: ConfigType) -> vol.Schema:
    """Return the reauth schema with only credentials (host is fixed from existing entry)."""
    return vol.Schema(
        {
            vol.Required(CONF_USERNAME, default=data.get(CONF_USERNAME)): TEXT_SELECTOR,
            _password_field(data=data): PASSWORD_SELECTOR,
        }
    )


def _get_step_placeholders(step: str, total: str) -> dict[str, str]:
    """Return description placeholders with step indicators."""
    return {
        "step_current": step,
        "step_total": total,
    }


def _get_retry_hint(error_type: str) -> str:
    """Return a retry hint based on the error type."""
    hints = {
        "invalid_auth": "verify_credentials",
        "cannot_connect": "check_network",
        "detection_failed": "check_ccu_settings",
        "invalid_config": "check_config_values",
    }
    return hints.get(error_type, "check_settings")


def _get_backend_title(*, backend: str | None) -> str:
    """Return the user-facing backend label for the {backend} flow-title placeholder."""
    return TITLE_BACKEND_LOOM if backend == BACKEND_LOOM else TITLE_BACKEND_CCU


def _get_effective_port(interface: Interface, tls: bool, data: ConfigType) -> int:
    """Get the effective port for an interface - custom or TLS-based default."""
    custom_ports: dict[str, int] = data.get(CONF_CUSTOM_PORTS, {})
    interfaces: dict[Interface, dict[str, Any]] = data.get(CONF_INTERFACE, {})

    # Check for custom port in new format
    if interface.value in custom_ports:
        return int(custom_ports[interface.value])

    # Check for custom port in legacy interface format
    if interface in interfaces and CONF_PORT in interfaces[interface]:
        port: int = interfaces[interface][CONF_PORT]
        # Only return if it's a custom (non-default) port
        if not is_interface_default_port(interface=interface, port=port):
            return port

    # Return TLS-based default
    return int(get_interface_default_port(interface=interface, tls=tls) or 0)


def _get_effective_json_port(tls: bool, data: ConfigType) -> int:
    """Get the effective JSON-RPC port - custom or TLS-based default."""
    custom_port: int | None = data.get(CONF_JSON_PORT)
    if custom_port and custom_port not in (DEFAULT_JSON_RPC_PORT, DEFAULT_JSON_RPC_TLS_PORT):
        return int(custom_port)
    return int(get_json_rpc_default_port(tls=tls))


def get_tls_interfaces_schema(data: ConfigType, show_custom_ports_option: bool = True) -> vol.Schema:
    """
    Return the TLS & interfaces schema (without ports - for simplified flow).

    Args:
        data: Configuration data
        show_custom_ports_option: Whether to show the custom port config checkbox

    """
    interfaces = data.get(CONF_INTERFACE, {})

    schema_dict: dict[Any, Any] = {
        # TLS settings
        vol.Required(CONF_TLS, default=data.get(CONF_TLS, False)): BOOLEAN_SELECTOR,
        vol.Required(CONF_VERIFY_TLS, default=data.get(CONF_VERIFY_TLS, False)): BOOLEAN_SELECTOR,
        # Interface checkboxes only (no ports)
        vol.Required(CONF_ENABLE_HMIP_RF, default=Interface.HMIP_RF in interfaces): BOOLEAN_SELECTOR,
        vol.Required(CONF_ENABLE_BIDCOS_RF, default=Interface.BIDCOS_RF in interfaces): BOOLEAN_SELECTOR,
        vol.Required(CONF_ENABLE_VIRTUAL_DEVICES, default=Interface.VIRTUAL_DEVICES in interfaces): BOOLEAN_SELECTOR,
        vol.Required(CONF_ENABLE_BIDCOS_WIRED, default=Interface.BIDCOS_WIRED in interfaces): BOOLEAN_SELECTOR,
        vol.Required(CONF_ENABLE_CCU_JACK, default=Interface.CCU_JACK in interfaces): BOOLEAN_SELECTOR,
        vol.Required(CONF_ENABLE_CUXD, default=Interface.CUXD in interfaces): BOOLEAN_SELECTOR,
    }

    # Add custom ports checkbox (for config flow, not for options flow which always shows ports)
    if show_custom_ports_option:
        schema_dict[vol.Optional(CONF_CUSTOM_PORT_CONFIG, default=False)] = BOOLEAN_SELECTOR

    return vol.Schema(schema_dict)


def get_port_config_schema(data: ConfigType) -> vol.Schema:
    """
    Return the port configuration schema (for custom port configuration).

    Shows only JSON-RPC port and ports for enabled interfaces.
    Callback settings have been moved to advanced configuration.
    """
    tls = data.get(CONF_TLS, False)
    interfaces = data.get(CONF_INTERFACE, {})

    schema_dict: dict[Any, Any] = {
        # JSON-RPC port (always shown)
        vol.Optional(CONF_JSON_PORT, default=_get_effective_json_port(tls, data)): PORT_SELECTOR_OPTIONAL,
    }

    # Add port fields only for enabled interfaces
    if Interface.HMIP_RF in interfaces:
        schema_dict[vol.Required(CONF_HMIP_RF_PORT, default=_get_effective_port(Interface.HMIP_RF, tls, data))] = (
            PORT_SELECTOR
        )
    if Interface.BIDCOS_RF in interfaces:
        schema_dict[vol.Required(CONF_BIDCOS_RF_PORT, default=_get_effective_port(Interface.BIDCOS_RF, tls, data))] = (
            PORT_SELECTOR
        )
    if Interface.VIRTUAL_DEVICES in interfaces:
        schema_dict[
            vol.Required(CONF_VIRTUAL_DEVICES_PORT, default=_get_effective_port(Interface.VIRTUAL_DEVICES, tls, data))
        ] = PORT_SELECTOR
        schema_dict[
            vol.Required(
                CONF_VIRTUAL_DEVICES_PATH,
                default=interfaces.get(Interface.VIRTUAL_DEVICES, {}).get(CONF_PATH, IF_VIRTUAL_DEVICES_PATH),
            )
        ] = TEXT_SELECTOR
    if Interface.BIDCOS_WIRED in interfaces:
        schema_dict[
            vol.Required(CONF_BIDCOS_WIRED_PORT, default=_get_effective_port(Interface.BIDCOS_WIRED, tls, data))
        ] = PORT_SELECTOR

    return vol.Schema(schema_dict)


def get_interface_schema(use_tls: bool, data: ConfigType) -> vol.Schema:
    """Return the full interface schema with TLS settings and interface ports (legacy/options flow)."""
    interfaces = data.get(CONF_INTERFACE, {})

    return vol.Schema(
        {
            # TLS settings at top
            vol.Required(CONF_TLS, default=use_tls): BOOLEAN_SELECTOR,
            vol.Required(CONF_VERIFY_TLS, default=data.get(CONF_VERIFY_TLS, False)): BOOLEAN_SELECTOR,
            # JSON-RPC port
            vol.Optional(CONF_JSON_PORT, default=data.get(CONF_JSON_PORT) or vol.UNDEFINED): PORT_SELECTOR_OPTIONAL,
            # Interface settings with ports
            vol.Required(CONF_ENABLE_HMIP_RF, default=Interface.HMIP_RF in interfaces): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_HMIP_RF_PORT, default=_get_effective_port(Interface.HMIP_RF, use_tls, data)
            ): PORT_SELECTOR,
            vol.Required(CONF_ENABLE_BIDCOS_RF, default=Interface.BIDCOS_RF in interfaces): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_BIDCOS_RF_PORT, default=_get_effective_port(Interface.BIDCOS_RF, use_tls, data)
            ): PORT_SELECTOR,
            vol.Required(
                CONF_ENABLE_VIRTUAL_DEVICES, default=Interface.VIRTUAL_DEVICES in interfaces
            ): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_VIRTUAL_DEVICES_PORT, default=_get_effective_port(Interface.VIRTUAL_DEVICES, use_tls, data)
            ): PORT_SELECTOR,
            vol.Required(CONF_VIRTUAL_DEVICES_PATH, default=IF_VIRTUAL_DEVICES_PATH): TEXT_SELECTOR,
            vol.Required(CONF_ENABLE_BIDCOS_WIRED, default=Interface.BIDCOS_WIRED in interfaces): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_BIDCOS_WIRED_PORT, default=_get_effective_port(Interface.BIDCOS_WIRED, use_tls, data)
            ): PORT_SELECTOR,
            vol.Required(CONF_ENABLE_CCU_JACK, default=Interface.CCU_JACK in interfaces): BOOLEAN_SELECTOR,
            vol.Required(CONF_ENABLE_CUXD, default=Interface.CUXD in interfaces): BOOLEAN_SELECTOR,
        }
    )


def _get_un_ignores(*, data: ConfigType, candidates: list[str]) -> tuple[list[str], list[str]]:
    """
    Return the stored un-ignored parameters and the parameters to choose from.

    The candidates come from the devices the central has loaded. A stored
    parameter that is none of them stays selected: its device may only be
    missing at the moment, and saving the form would delete its entities.
    """
    stored = list(data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_UN_IGNORES, DEFAULT_UN_IGNORES))
    return stored, [*candidates, *(parameter for parameter in stored if parameter not in candidates)]


def get_advanced_schema(data: ConfigType, all_un_ignore_parameters: list[str]) -> vol.Schema:
    """Return the advanced schema with all fields including callback settings."""
    stored_un_ignores, un_ignore_options = _get_un_ignores(data=data, candidates=all_un_ignore_parameters)

    advanced_schema = vol.Schema(
        {
            # Callback settings (moved here from port config)
            vol.Optional(CONF_CALLBACK_HOST, default=data.get(CONF_CALLBACK_HOST) or vol.UNDEFINED): TEXT_SELECTOR,
            vol.Optional(
                CONF_CALLBACK_PORT_XML_RPC, default=data.get(CONF_CALLBACK_PORT_XML_RPC) or vol.UNDEFINED
            ): PORT_SELECTOR_OPTIONAL,
            vol.Required(
                CONF_LISTEN_ON_ALL_IP,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_LISTEN_ON_ALL_IP, DEFAULT_LISTEN_ON_ALL_IP),
            ): BOOLEAN_SELECTOR,
            # Program/Sysvar scanning
            vol.Required(
                CONF_ENABLE_PROGRAM_SCAN,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_ENABLE_PROGRAM_SCAN, DEFAULT_ENABLE_PROGRAM_SCAN),
            ): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_PROGRAM_MARKERS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_PROGRAM_MARKERS, DEFAULT_PROGRAM_MARKERS),
            ): SelectSelector(
                config=SelectSelectorConfig(
                    mode=SelectSelectorMode.DROPDOWN,
                    multiple=True,
                    sort=True,
                    options=[str(v) for v in DescriptionMarker if v != DescriptionMarker.HAHM],
                )
            ),
            vol.Required(
                CONF_ENABLE_SYSVAR_SCAN,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_ENABLE_SYSVAR_SCAN, DEFAULT_ENABLE_SYSVAR_SCAN),
            ): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_SYSVAR_MARKERS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_SYSVAR_MARKERS, DEFAULT_SYSVAR_MARKERS),
            ): SelectSelector(
                config=SelectSelectorConfig(
                    mode=SelectSelectorMode.DROPDOWN,
                    multiple=True,
                    sort=True,
                    options=[str(v) for v in DescriptionMarker],
                )
            ),
            vol.Required(
                CONF_SYS_SCAN_INTERVAL,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_SYS_SCAN_INTERVAL, DEFAULT_SYS_SCAN_INTERVAL),
            ): SCAN_INTERVAL_SELECTOR,
            vol.Required(
                CONF_COMMAND_RETRY_MAX_ATTEMPTS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_COMMAND_RETRY_MAX_ATTEMPTS, DEFAULT_COMMAND_RETRY_MAX_ATTEMPTS
                ),
            ): COMMAND_RETRY_MAX_ATTEMPTS_SELECTOR,
            vol.Required(
                CONF_COMMAND_THROTTLE_INTERVAL,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_COMMAND_THROTTLE_INTERVAL, DEFAULT_COMMAND_THROTTLE_INTERVAL
                ),
            ): COMMAND_THROTTLE_INTERVAL_SELECTOR,
            vol.Required(
                CONF_ENABLE_SYSTEM_NOTIFICATIONS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_ENABLE_SYSTEM_NOTIFICATIONS, DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS
                ),
            ): BOOLEAN_SELECTOR,
            # MQTT settings
            vol.Required(
                CONF_ENABLE_MQTT,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_ENABLE_MQTT, DEFAULT_ENABLE_MQTT),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_MQTT_PREFIX,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_MQTT_PREFIX, DEFAULT_MQTT_PREFIX),
            ): TEXT_SELECTOR,
            vol.Optional(
                CONF_UN_IGNORES,
                default=stored_un_ignores,
            ): SelectSelector(
                config=SelectSelectorConfig(
                    mode=SelectSelectorMode.DROPDOWN,
                    multiple=True,
                    sort=False,
                    options=un_ignore_options,
                )
            ),
            vol.Optional(
                CONF_ENABLE_SUB_DEVICES,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_ENABLE_SUB_DEVICES, DEFAULT_ENABLE_SUB_DEVICES),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_DISABLE_CONFIG_PANEL,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_DISABLE_CONFIG_PANEL, DEFAULT_DISABLE_CONFIG_PANEL),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_ENABLE_LIGHT_LAST_BRIGHTNESS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_ENABLE_LIGHT_LAST_BRIGHTNESS, DEFAULT_ENABLE_LIGHT_LAST_BRIGHTNESS
                ),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE, DEFAULT_USE_GROUP_CHANNEL_FOR_COVER_STATE
                ),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_OPTIONAL_SETTINGS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_OPTIONAL_SETTINGS, DEFAULT_OPTIONAL_SETTINGS),
            ): SelectSelector(
                config=SelectSelectorConfig(
                    mode=SelectSelectorMode.DROPDOWN,
                    multiple=True,
                    sort=True,
                    options=[str(v) for v in OptionalSettings],
                )
            ),
        }
    )
    if not un_ignore_options:
        del advanced_schema.schema[CONF_UN_IGNORES]
    return advanced_schema


def get_advanced_settings_schema(data: ConfigType, all_un_ignore_parameters: list[str]) -> vol.Schema:
    """Return the advanced settings schema without program/sysvar fields (for options flow menu)."""
    stored_un_ignores, un_ignore_options = _get_un_ignores(data=data, candidates=all_un_ignore_parameters)

    advanced_settings_schema = vol.Schema(
        {
            # Callback settings (moved here from connection step)
            vol.Optional(CONF_CALLBACK_HOST, default=data.get(CONF_CALLBACK_HOST) or vol.UNDEFINED): TEXT_SELECTOR,
            vol.Optional(
                CONF_CALLBACK_PORT_XML_RPC, default=data.get(CONF_CALLBACK_PORT_XML_RPC) or vol.UNDEFINED
            ): PORT_SELECTOR_OPTIONAL,
            vol.Required(
                CONF_ENABLE_SYSTEM_NOTIFICATIONS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_ENABLE_SYSTEM_NOTIFICATIONS, DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS
                ),
            ): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_LISTEN_ON_ALL_IP,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_LISTEN_ON_ALL_IP, DEFAULT_LISTEN_ON_ALL_IP),
            ): BOOLEAN_SELECTOR,
            vol.Required(
                CONF_ENABLE_MQTT,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_ENABLE_MQTT, DEFAULT_ENABLE_MQTT),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_MQTT_PREFIX,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_MQTT_PREFIX, DEFAULT_MQTT_PREFIX),
            ): TEXT_SELECTOR,
            vol.Required(
                CONF_COMMAND_RETRY_MAX_ATTEMPTS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_COMMAND_RETRY_MAX_ATTEMPTS, DEFAULT_COMMAND_RETRY_MAX_ATTEMPTS
                ),
            ): COMMAND_RETRY_MAX_ATTEMPTS_SELECTOR,
            vol.Required(
                CONF_COMMAND_THROTTLE_INTERVAL,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_COMMAND_THROTTLE_INTERVAL, DEFAULT_COMMAND_THROTTLE_INTERVAL
                ),
            ): COMMAND_THROTTLE_INTERVAL_SELECTOR,
            vol.Optional(
                CONF_UN_IGNORES,
                default=stored_un_ignores,
            ): SelectSelector(
                config=SelectSelectorConfig(
                    mode=SelectSelectorMode.DROPDOWN,
                    multiple=True,
                    sort=False,
                    options=un_ignore_options,
                )
            ),
            vol.Optional(
                CONF_ENABLE_SUB_DEVICES,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_ENABLE_SUB_DEVICES, DEFAULT_ENABLE_SUB_DEVICES),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_DISABLE_CONFIG_PANEL,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_DISABLE_CONFIG_PANEL, DEFAULT_DISABLE_CONFIG_PANEL),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_ENABLE_LIGHT_LAST_BRIGHTNESS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_ENABLE_LIGHT_LAST_BRIGHTNESS, DEFAULT_ENABLE_LIGHT_LAST_BRIGHTNESS
                ),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(
                    CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE, DEFAULT_USE_GROUP_CHANNEL_FOR_COVER_STATE
                ),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_OPTIONAL_SETTINGS,
                default=data.get(CONF_ADVANCED_CONFIG, {}).get(CONF_OPTIONAL_SETTINGS, DEFAULT_OPTIONAL_SETTINGS),
            ): SelectSelector(
                config=SelectSelectorConfig(
                    mode=SelectSelectorMode.DROPDOWN,
                    multiple=True,
                    sort=True,
                    options=[str(v) for v in OptionalSettings],
                )
            ),
        }
    )
    if not un_ignore_options:
        del advanced_settings_schema.schema[CONF_UN_IGNORES]
    return advanced_settings_schema


def get_loom_advanced_settings_schema(data: ConfigType) -> vol.Schema:
    """Return the reduced advanced-settings schema for the openccu-loom backend.

    The daemon owns CCU-behaviour parity (hub scans, markers, light/cover
    behaviour, firmware, device creation) per-central, so only the HA-side
    toggles remain configurable here. Callbacks, MQTT, command pacing and
    interface/parameter options are the daemon's concern and are omitted.

    The config-panel toggle is omitted too: on a loom entry the panel hosts
    the daemon's device editor (``loom_editor``) instead of this
    integration's own device pages, which answer ``not_supported`` there.
    """
    advanced_config = data.get(CONF_ADVANCED_CONFIG, {})
    return vol.Schema(
        {
            vol.Required(
                CONF_ENABLE_SYSTEM_NOTIFICATIONS,
                default=advanced_config.get(CONF_ENABLE_SYSTEM_NOTIFICATIONS, DEFAULT_ENABLE_SYSTEM_NOTIFICATIONS),
            ): BOOLEAN_SELECTOR,
            vol.Optional(
                CONF_ENABLE_SUB_DEVICES,
                default=advanced_config.get(CONF_ENABLE_SUB_DEVICES, DEFAULT_ENABLE_SUB_DEVICES),
            ): BOOLEAN_SELECTOR,
        }
    )


async def _async_validate_config_and_get_system_information(
    hass: HomeAssistant, data: ConfigType, entry_id: str
) -> SystemInformation | None:
    """Validate the user input allows us to connect."""
    control_config = ControlConfig(hass=hass, entry_id=entry_id, data=data)
    await control_config.check_config()
    return await validate_config_and_get_system_information(control_config=control_config)


async def _async_detect_backend(
    host: str,
    username: str,
    password: str,
    verify_tls: bool = False,
    allow_unencrypted: bool = True,
) -> BackendDetectionResult | None:
    """Detect backend type and available interfaces."""
    config = DetectionConfig(
        host=host,
        username=username,
        password=password,
        verify_tls=verify_tls,
        allow_unencrypted=allow_unencrypted,
    )
    return await detect_backend(config=config)


async def _async_probe_tls_port(*, host: str, port: int) -> bool | None:
    """Return whether the certificate on a port is trusted, or None when the port does not speak TLS."""
    try:
        async with asyncio.timeout(CCU_TLS_PROBE_TIMEOUT_SECONDS):
            _, writer = await asyncio.open_connection(host=host, port=port, ssl=get_tls_context(verify_tls=True))
    except ssl.SSLCertVerificationError:
        return False
    except OSError, ValueError:
        # Nothing listens, no answer in time, no TLS, or a name that cannot be resolved.
        return None
    writer.close()
    return True


async def _async_probe_ccu_tls(*, host: str) -> bool | None:
    """
    Find out without a credential whether a CCU offers encrypted connections.

    Returns:
        None when no RPC port of the CCU speaks TLS, else whether Home
        Assistant trusts the certificates it presents.

    """
    rpc_ports = [ports[1] for ports in (DETECTION_PORT_HMIP_RF, DETECTION_PORT_BIDCOS_RF, DETECTION_PORT_BIDCOS_WIRED)]
    *rpc_results, json_rpc_result = await asyncio.gather(
        *(_async_probe_tls_port(host=host, port=port) for port in (*rpc_ports, DEFAULT_JSON_RPC_TLS_PORT))
    )
    if all(result is None for result in rpc_results):
        return None
    return all(result is not False for result in (*rpc_results, json_rpc_result))


def _identifying_serial(*, system_information: SystemInformation | None) -> str | None:
    """Return the serial a connection reached, or None when it identifies no system.

    ``unknown`` and the dummy serial of a CUxD-only answer identify none.
    """
    serial = system_information.serial if system_information is not None else None
    if not serial or serial.lower() == "unknown" or serial.endswith(f"_{DUMMY_SERIAL}"):
        return None
    return serial


def _other_serial(*, entry: ConfigEntry, system_information: SystemInformation | None) -> str | None:
    """Return the serial of the system an edited entry reached when it is not the entry's own, else None."""
    serial = _identifying_serial(system_information=system_information)
    if serial is None or not entry.unique_id or serial.lower() == entry.unique_id.lower():
        return None
    return serial


@callback
def _async_is_serial_taken(*, hass: HomeAssistant, entry: ConfigEntry, serial: str) -> bool:
    """Return whether another entry is set up for the serial; an ignored discovery is none."""
    return any(
        other.unique_id == serial
        for other in hass.config_entries.async_entries(DOMAIN, include_ignore=False)
        if other.entry_id != entry.entry_id
    )


async def _async_move_ccu_entry(*, hass: HomeAssistant, entry: ConfigEntry, new_serial: str, data: ConfigType) -> None:
    """Move a CCU entry onto a system with another serial and reload it once."""
    from . import _async_realign_hub_unique_ids  # noqa: PLC0415

    _LOGGER.warning(
        "Moving %s to new hardware (%s -> %s); re-anchoring hub entities and reloading",
        entry.data.get(CONF_INSTANCE_NAME),
        entry.unique_id,
        new_serial,
    )
    await _async_realign_hub_unique_ids(hass, entry, central_id=new_serial[-10:].lower())
    changed = hass.config_entries.async_update_entry(entry, unique_id=new_serial, data=data)
    if not (changed and entry.state is ConfigEntryState.LOADED):
        hass.config_entries.async_schedule_reload(entry.entry_id)


@dataclass(frozen=True, slots=True, kw_only=True)
class LoomConnectionCheck:
    """The outcome of asking a daemon for its CCUs with an entry's connection."""

    #: Form error key and the placeholder for it; None when the daemon answered.
    failure: tuple[str, str] | None = None
    #: The CCUs of the daemon when none of them is the entry's.
    other_ccus: str | None = None


def _other_ccus(*, ccus: list[dict[str, Any]], serial: str | None) -> str | None:
    """
    Name the CCUs of a daemon when none of them is the entry's, else return None.

    A central that moved to other hardware keeps the entry's serial as
    ``key_serial``. A central without a serial is still connecting, or the
    token may not read it: that says nothing.
    """
    if not serial or not ccus or not all(ccu.get("serial") for ccu in ccus):
        return None
    known = {str(ccu.get(key) or "").lower() for ccu in ccus for key in ("serial", "key_serial")}
    if serial.lower() in known:
        return None
    return ", ".join(f"{ccu['name']} ({ccu['serial']})" for ccu in ccus)


class _PlainPlaceholdersMixin(ConfigEntryBaseFlow):
    """Show names and error texts of a CCU, a daemon or an announcement as plain text."""

    @callback
    def async_abort(self, **kwargs: Any) -> ConfigFlowResult:
        """Abort the flow."""
        return super().async_abort(**_with_plain_placeholders(kwargs=kwargs))

    @callback
    def async_show_form(self, **kwargs: Any) -> ConfigFlowResult:
        """Return the definition of a form."""
        return super().async_show_form(**_with_plain_placeholders(kwargs=kwargs))

    @callback
    def async_show_progress(self, **kwargs: Any) -> ConfigFlowResult:
        """Return the definition of a progress dialog."""
        return super().async_show_progress(**_with_plain_placeholders(kwargs=kwargs))


def _connection_label(*, data: Mapping[str, Any]) -> str:
    """Return what an entry's data connects to: the backend and its address."""
    host = str(data.get(CONF_HOST, ""))
    if data.get(CONF_BACKEND, BACKEND_CCU) != BACKEND_LOOM:
        return f"CCU {host}"
    if port := data.get(CONF_LOOM_PORT):
        host = f"{host}:{port}"
    return f"openccu-loom {host}"


def _other_ccu_placeholders(*, entry: ConfigEntry, ccus: str) -> dict[str, str]:
    """Return the placeholders of the step that asks about a daemon without the entry's CCU."""
    return {CONF_NAME: entry.title, "serial": entry.unique_id or "", "centrals": ccus}


def _switched_entry_data(*, entry_data: Mapping[str, Any], data: ConfigType) -> ConfigType:
    """
    Return the data of an entry that is switched to the other backend in place.

    The entry keeps no credential but the one the flow collected: a switch back
    asks for it. The instance name keys the entity naming and stays. The reload
    re-keys the entities via the unique_id migration in ``__init__``.
    """
    switched = dict(entry_data)
    for credential_key in (*CCU_CREDENTIAL_KEYS, *LOOM_CREDENTIAL_KEYS):
        switched.pop(credential_key, None)
    switched.update(data)
    switched[CONF_INSTANCE_NAME] = entry_data[CONF_INSTANCE_NAME]
    entry_config = entry_data.get(CONF_ADVANCED_CONFIG, {})
    flow_config = data.get(CONF_ADVANCED_CONFIG, {})
    # To the daemon an explicit choice on the entry wins over the form's
    # default; to the CCU the advanced step of the flow wins.
    switched[CONF_ADVANCED_CONFIG] = (
        {**flow_config, **entry_config} if data[CONF_BACKEND] == BACKEND_LOOM else {**entry_config, **flow_config}
    )
    return switched


def _with_plain_placeholders(*, kwargs: dict[str, Any]) -> dict[str, Any]:
    """Return the arguments of a flow result with plain description placeholders."""
    if (placeholders := kwargs.get("description_placeholders")) is None:
        return kwargs
    return {**kwargs, "description_placeholders": plain_placeholders(placeholders=placeholders)}


class DomainConfigFlow(_PlainPlaceholdersMixin, ConfigFlow, domain=DOMAIN):
    """Handle the instance flow for Homematic(IP) Local for OpenCCU."""

    VERSION = ENTRY_VERSION
    MINOR_VERSION = ENTRY_MINOR_VERSION

    def __init__(self) -> None:
        """Init the ConfigFlow."""
        self.data: ConfigType = {}
        self.serial: str | None = None
        # openccu-loom mDNS discovery state (carried across token/CCU steps).
        self._loom_discovery: dict[str, Any] = {}
        self._loom_token: str | None = None
        self._loom_enable_sub_devices: bool = DEFAULT_LOOM_ENABLE_SUB_DEVICES
        # User-chosen instance name from the manual loom form; discovered
        # daemons name the entry after the selected CCU instead.
        self._loom_instance_name: str | None = None
        self._loom_ccus: list[dict[str, Any]] = []
        # The serial a direct-CCU reconfiguration reached when it is not the entry's.
        self._move_serial: str | None = None
        # A configured entry of the other backend and what the flow collected
        # for it; set while the user is asked to confirm the switch.
        self._backend_switch: dict[str, Any] | None = None
        # The changed data of a loom entry whose daemon does not serve the
        # entry's CCU, and the reason to end with; set while the user is asked.
        self._loom_other_ccu: dict[str, Any] | None = None
        # The rejected certificate of a discovered daemon leads to the manual form.
        self._loom_form_error: str | None = None
        # The CCU host the user agreed to talk to without encryption.
        self._unencrypted_host: str | None = None
        self._needs_unencrypted_consent: bool = False
        self._loom_discovered_daemons: list[dict[str, Any]] = []
        self._loom_skip_browse: bool = False
        # openccu-lite box token as entry data; empty for a direct daemon.
        self._loom_box: dict[str, str] = {}
        # A configured loom entry and the address a daemon serving its CCU
        # announced; set while the operator is asked to confirm a move.
        self._loom_move: dict[str, Any] | None = None
        # Which credential fields the daemon in hand offers; decided once per
        # daemon before its credentials form is first shown.
        self._loom_offer: LoomLoginOffer | None = None
        # What the pairing step pairs with: the daemon itself, or the
        # openccu-lite box (for the token that opens the box's gate).
        self._pair_kind: str = "daemon"
        self._pair_origin: str = "loom_credentials"
        self._pair_pending_input: ConfigType | None = None
        self._pair_session: Any = None
        self._pair_task: asyncio.Task[Any] | None = None
        self._pair_error_key: str | None = None
        self._detection_result: BackendDetectionResult | None = None
        self._detection_task: asyncio.Task[None] | None = None
        self._detection_start_time: float | None = None
        self._detection_error: str | None = None
        self._detection_error_detail: str | None = None
        self._validation_error: str | None = None
        self._undetected_interfaces: list[Interface] = []

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Get the options flow for this handler."""
        return HomematicIPLocalOptionsFlowHandler(config_entry)

    async def async_step_advanced(
        self,
        advanced_input: ConfigType | None = None,
    ) -> ConfigFlowResult:
        """Handle the advanced step."""
        if advanced_input is None:
            _LOGGER.debug("ConfigFlow.step_advanced, no user input")
            return self.async_show_form(
                step_id="advanced",
                data_schema=get_advanced_schema(
                    data=self.data,
                    all_un_ignore_parameters=[],
                ),
                description_placeholders=_get_step_placeholders(STEP_ADVANCED, TOTAL_STEPS_ADVANCED),
            )
        _update_advanced_input(data=self.data, advanced_input=advanced_input)
        if (rival := async_get_mqtt_prefix_rival(hass=self.hass, entry_id=None, data=self.data)) is not None:
            return self.async_show_form(
                step_id="advanced",
                data_schema=get_advanced_schema(data=self.data, all_un_ignore_parameters=[]),
                errors={CONF_MQTT_PREFIX: "mqtt_prefix_in_use"},
                description_placeholders={
                    **_get_step_placeholders(STEP_ADVANCED, TOTAL_STEPS_ADVANCED),
                    "other": rival.title,
                },
            )
        return await self._validate_and_finish_config_flow()

    async def async_step_backend_switch(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Confirm switching a configured entry to the other backend."""
        switch = self._backend_switch
        entry = self.hass.config_entries.async_get_entry(switch["entry_id"]) if switch else None
        if switch is None or entry is None:
            return self.async_abort(reason="reconfigure_failed")
        if user_input is None:
            self._set_confirm_only()
            return self.async_show_form(
                step_id="backend_switch",
                description_placeholders={
                    CONF_NAME: entry.title,
                    "serial": entry.unique_id or "",
                    "old": _connection_label(data=entry.data),
                    "new": _connection_label(data=switch["data"]),
                },
            )
        return self._async_update_reload_and_abort_entry(
            entry=entry,
            data=_switched_entry_data(entry_data=entry.data, data=switch["data"]),
            reason="backend_switched",
        )

    async def async_step_central(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle the initial step."""
        if user_input is not None:
            self.data = _get_ccu_data(self.data, user_input=user_input)
            # Check if user wants to skip backend detection
            if user_input.get(CONF_SKIP_BACKEND_DETECTION, False):
                _LOGGER.debug("User skipped backend detection")
                # Skip directly to interface step without detection
                return await self.async_step_interface()
            self._async_start_detection()
            return await self.async_step_detect()

        return self.async_show_form(
            step_id="central",
            data_schema=get_domain_schema(data=self.data),
            description_placeholders=_get_step_placeholders(STEP_CENTRAL, TOTAL_STEPS_BASIC),
        )

    async def async_step_central_error(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle return to central step with validation error."""
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = _get_step_placeholders(STEP_CENTRAL, TOTAL_STEPS_BASIC)

        if self._detection_error:
            errors["base"] = self._detection_error
            # Always set invalid_items placeholder to avoid showing literal [{invalid_items}] in message
            description_placeholders["invalid_items"] = self._detection_error_detail or self.data.get(CONF_HOST, "")
            # Add detailed error information
            description_placeholders["error_detail"] = self._detection_error_detail or ""
            description_placeholders["retry_hint"] = _get_retry_hint(self._detection_error)

        # Reset detection error state
        self._detection_error = None
        self._detection_error_detail = None

        return self.async_show_form(
            step_id="central",
            data_schema=get_domain_schema(data=self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_central_unencrypted(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Confirm signing in to a CCU that offers no encrypted connection."""
        host = self.data[CONF_HOST]
        # A detection that ends at once hands on the input of the central step,
        # which is no answer to this question.
        if user_input is None or CONF_HOST in user_input:
            return self.async_show_form(
                step_id="central_unencrypted",
                data_schema=vol.Schema({}),
                description_placeholders={CONF_HOST: host},
            )
        self._unencrypted_host = host
        self._async_start_detection()
        return await self.async_step_detect()

    async def async_step_configure_advanced(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Go to advanced configuration."""
        return await self.async_step_advanced()

    async def async_step_detect(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle the backend detection step."""
        # Wait briefly for task to complete if it's very fast
        if self._detection_task and not self._detection_task.done():
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(asyncio.shield(self._detection_task), timeout=0.1)

        if self._detection_task and not self._detection_task.done():
            # Check for timeout
            if self._detection_start_time is not None:
                elapsed = time.monotonic() - self._detection_start_time
                if elapsed > BACKEND_DETECTION_TIMEOUT:
                    _LOGGER.warning(
                        "Backend detection timed out after %.1fs for host %s - proceeding with manual configuration",
                        elapsed,
                        self.data.get(CONF_HOST, "unknown"),
                    )
                    # Cancel the task and proceed with graceful degradation
                    self._detection_task.cancel()
                    self._detection_task = None
                    self._detection_start_time = None
                    self._detection_result = None
                    self._needs_unencrypted_consent = False
                    # Continue to interface step for manual configuration
                    return self.async_show_progress_done(next_step_id="interface")

            # Still running within timeout - show progress
            return self.async_show_progress(
                step_id="detect",
                progress_action="detect_backend",
                progress_task=self._detection_task,
            )

        # Task is done; a changed address on the first form starts a new one
        self._detection_task = None
        self._detection_start_time = None
        if self._needs_unencrypted_consent:
            return self.async_show_progress_done(next_step_id="central_unencrypted")
        if self._detection_error:
            _LOGGER.debug(
                "Backend detection failed with error '%s' - proceeding to manual configuration",
                self._detection_error,
            )
            # Continue to interface step instead of showing error
            return self.async_show_progress_done(next_step_id="interface")

        # Detection complete successfully, proceed to interface step
        return self.async_show_progress_done(next_step_id="interface")

    async def async_step_finish_or_configure(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Show menu to choose between finishing setup or configuring advanced options."""
        description_placeholders: dict[str, str] = {"undetected_interfaces_warning": ""}

        # Check for undetected interfaces and add warning if necessary
        self._undetected_interfaces = self._get_undetected_interfaces()
        if self._undetected_interfaces:
            undetected_names = ", ".join(i.value for i in self._undetected_interfaces)
            description_placeholders["undetected_interfaces_warning"] = (
                f"\n\n**Warning:** The following interfaces were enabled but not detected "
                f"on the CCU: {undetected_names}. These interfaces may not work correctly."
            )
            _LOGGER.warning(
                "The following interfaces were enabled but not detected on the CCU: %s",
                undetected_names,
            )

        return self.async_show_menu(
            step_id="finish_or_configure",
            menu_options=["finish_setup", "configure_advanced"],
            description_placeholders=description_placeholders,
        )

    async def async_step_finish_setup(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Finish the config flow without advanced settings."""
        return await self._validate_and_finish_config_flow()

    async def async_step_interface(
        self,
        interface_input: ConfigType | None = None,
    ) -> ConfigFlowResult:
        """Handle the interface step (TLS + interface checkboxes, optional custom ports)."""
        # Only process interface_input if it actually contains interface fields
        # (not if it's leftover user_input from previous steps)
        if interface_input is not None and CONF_ENABLE_HMIP_RF in interface_input:
            # Use simplified update function (automatic ports based on TLS)
            _update_tls_interfaces_input(data=self.data, interface_input=interface_input)

            # Check if user wants to configure custom ports
            if interface_input.get(CONF_CUSTOM_PORT_CONFIG, False):
                _LOGGER.debug("User requested custom port configuration")
                return await self.async_step_port_config()

            # Check for undetected interfaces BEFORE validation
            undetected = self._get_undetected_interfaces()
            if undetected:
                undetected_names = ", ".join(i.value for i in undetected)
                _LOGGER.warning(
                    "User enabled interfaces that were not detected on the CCU: %s",
                    undetected_names,
                )
                placeholders = _get_step_placeholders(STEP_INTERFACE, TOTAL_STEPS_BASIC)
                placeholders["detected_interfaces"] = "-"
                if self._detection_result:
                    placeholders["detected_backend"] = self._detection_result.backend.value
                    placeholders["detected_interfaces"] = ", ".join(
                        i.value for i in self._detection_result.available_interfaces
                    )
                    placeholders["detected_tls"] = str(
                        self._detection_result.tls or self._detection_result.https_redirect_enabled
                    )
                placeholders["invalid_items"] = undetected_names
                return self.async_show_form(
                    step_id="interface",
                    data_schema=get_tls_interfaces_schema(data=self.data),
                    errors={"base": "interface_not_available"},
                    description_placeholders=placeholders,
                )

            # User didn't request custom ports - validate with defaults
            try:
                await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id="validate"
                )
                # Validation successful - proceed to finish or advanced config
                return await self.async_step_finish_or_configure()
            except AuthFailure:
                # Auth errors should go back to central step - changing ports won't fix auth
                _LOGGER.debug("Authentication failed, returning to central step")
                self._detection_error = "invalid_auth"
                self._detection_error_detail = self.data.get(CONF_HOST, "")
                return await self.async_step_central_error()
            except (NoConnectionException, InvalidConfig, BaseHomematicException) as ex:
                # Connection/config errors - stay on interface page so user can adjust settings
                _LOGGER.debug("Validation failed, showing error on interface page: %s", ex)
                error_msg = str(ex) or self.data.get(CONF_HOST, "")
                placeholders = _get_step_placeholders(STEP_INTERFACE, TOTAL_STEPS_BASIC)
                placeholders["detected_interfaces"] = "-"
                if self._detection_result:
                    placeholders["detected_backend"] = self._detection_result.backend.value
                    placeholders["detected_interfaces"] = ", ".join(
                        i.value for i in self._detection_result.available_interfaces
                    )
                    placeholders["detected_tls"] = str(
                        self._detection_result.tls or self._detection_result.https_redirect_enabled
                    )
                placeholders["invalid_items"] = error_msg
                return self.async_show_form(
                    step_id="interface",
                    data_schema=get_tls_interfaces_schema(data=self.data),
                    errors={"base": "cannot_connect"},
                    description_placeholders=placeholders,
                )

        _LOGGER.debug("ConfigFlow.step_interface, no user input")
        placeholders = _get_step_placeholders(STEP_INTERFACE, TOTAL_STEPS_BASIC)
        placeholders["detected_interfaces"] = "-"
        # Add detection result info if available
        if self._detection_result:
            placeholders["detected_backend"] = self._detection_result.backend.value
            placeholders["detected_interfaces"] = ", ".join(
                i.value for i in self._detection_result.available_interfaces
            )
            placeholders["detected_tls"] = str(
                self._detection_result.tls or self._detection_result.https_redirect_enabled
            )
        return self.async_show_form(
            step_id="interface",
            data_schema=get_tls_interfaces_schema(data=self.data),
            description_placeholders=placeholders,
        )

    async def async_step_loom(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Configure an openccu-loom daemon backend (mDNS browse → manual).

        The manual form takes the daemon's address only. On submit the flow
        asks the daemon — or, when its port does not answer, the openccu-lite
        box in front of it — which sign-in it offers, and continues with the
        credentials step that shows just those fields.
        """
        # On entry (no input yet) actively browse for daemons and offer a
        # selection; fall back to the manual form when none are found or the
        # user opted out of discovery in the pick step.
        if (
            user_input is None
            and self._loom_form_error is None
            and not self._loom_skip_browse
            and (daemons := await _async_browse_loom_daemons(self.hass))
        ):
            self._loom_discovered_daemons = daemons
            return await self.async_step_loom_pick()
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {
            "invalid_items": "",
            "error_detail": "",
            "retry_hint": "",
        }
        if self._loom_form_error is not None:
            errors["base"], self._loom_form_error = self._loom_form_error, None
            description_placeholders["invalid_items"] = self.data[CONF_HOST]
        if user_input is not None:
            self.data = {
                CONF_BACKEND: BACKEND_LOOM,
                CONF_INSTANCE_NAME: user_input[CONF_INSTANCE_NAME],
                CONF_HOST: user_input[CONF_HOST],
                CONF_TLS: user_input.get(CONF_TLS, True),
                CONF_VERIFY_TLS: user_input.get(CONF_VERIFY_TLS, True),
                CONF_ADVANCED_CONFIG: {
                    CONF_ENABLE_SUB_DEVICES: user_input.get(CONF_ENABLE_SUB_DEVICES, DEFAULT_LOOM_ENABLE_SUB_DEVICES)
                },
            }
            if (port := user_input.get(CONF_LOOM_PORT)) is not None:
                self.data[CONF_LOOM_PORT] = int(port)
            try:
                offer = await self._async_manual_loom_offer()
            except LoomCertificateError:
                errors["base"] = "loom_certificate"
            else:
                if offer is not None:
                    self._loom_offer = offer
                    return await self.async_step_loom_credentials()
                errors["base"] = "cannot_connect"
            description_placeholders["invalid_items"] = self.data[CONF_HOST]
        return self.async_show_form(
            step_id="loom",
            data_schema=get_loom_schema(data=self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_loom_credentials(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Collect the credential the manually entered daemon offers, then list its CCUs.

        The credential is pasted or obtained by pairing (with the daemon, or
        with the openccu-lite box in front of it); either pairing re-enters
        this step with the token. The step validates the daemon connection,
        lists its CCUs and routes into the shared CCU-selection step, so
        manual setups are serial-keyed (dedup, in-place backend switch) like
        discovered ones.
        """
        offer = self._loom_offer or loom_login_offer(deployment_kind=None, login_paths=frozenset(), box_gate=False)
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {
            CONF_HOST: self.data.get(CONF_HOST, ""),
            "address": _loom_address(data=self.data, offer=offer),
            "invalid_items": "",
            "error_detail": "",
            "retry_hint": "",
        }
        form_data: ConfigType = {**self.data, **(user_input or {})}
        if self._pair_error_key is not None:
            errors["base"], self._pair_error_key = self._pair_error_key, None
        if not offer.can_authenticate:
            errors["base"] = "loom_no_supported_login"
            user_input = None
        box = _loom_box_data(user_input=user_input, offer=offer) if user_input is not None else {}
        form_error = (
            _loom_form_error(user_input=user_input, offer=offer, tls=self.data[CONF_TLS])
            if user_input is not None
            else None
        )
        if form_error is not None:
            errors["base"] = form_error
        elif user_input is not None:
            # Only this submission's credential counts; an earlier attempt's stays out.
            for key in (CONF_LOOM_TOKEN, CONF_LOOM_BOX, CONF_LOOM_BOX_TOKEN):
                self.data.pop(key, None)
            # Kept so a failed pairing re-renders the form with the confirmation.
            self.data[CONF_LOOM_ALLOW_UNENCRYPTED] = bool(user_input.get(CONF_LOOM_ALLOW_UNENCRYPTED))
            if (pairing := await self._async_loom_credentials(user_input=user_input, box=box, offer=offer)) is not None:
                return pairing
            try:
                await ControlConfig(hass=self.hass, entry_id="validate", data=self.data).check_config()
                ccus = await _async_loom_list_ccus(
                    self.hass,
                    host=self.data[CONF_HOST],
                    port=self.data.get(CONF_LOOM_PORT),
                    tls=self.data[CONF_TLS],
                    verify_tls=self.data.get(CONF_VERIFY_TLS, True),
                    token=self.data.get(CONF_LOOM_TOKEN, ""),
                    base_path=None,
                    box=box,
                )
            except AuthFailure:
                errors["base"] = "invalid_auth"
                description_placeholders["invalid_items"] = self.data.get(CONF_HOST, "")
            except InvalidConfig as exc:
                _LOGGER.warning("Loom backend config invalid: %s", exc)
                errors["base"] = "invalid_config"
                description_placeholders["invalid_items"] = (exc.args[0] if exc.args else "") or self.data.get(
                    CONF_HOST, ""
                )
            except _loom_incompatible_version_error():
                # Must precede BaseHomematicException, which it subclasses.
                errors["base"] = "incompatible_version"
                description_placeholders["invalid_items"] = self.data.get(CONF_HOST, "")
            except BaseHomematicException as exc:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = (exc.args[0] if exc.args else "") or self.data.get(
                    CONF_HOST, ""
                )
            else:
                if not ccus:
                    errors["base"] = "no_ccus"
                else:
                    # Route into the shared CCU-selection step so manual
                    # setups get the same serial-keyed dedup and in-place
                    # backend switch as discovered daemons.
                    self._loom_token = self.data.get(CONF_LOOM_TOKEN)
                    self._loom_box = box
                    self._loom_enable_sub_devices = self.data[CONF_ADVANCED_CONFIG][CONF_ENABLE_SUB_DEVICES]
                    self._loom_instance_name = self.data[CONF_INSTANCE_NAME]
                    announced = self._loom_discovery
                    self._loom_discovery = {
                        CONF_HOST: self.data[CONF_HOST],
                        CONF_TLS: self.data[CONF_TLS],
                        CONF_VERIFY_TLS: self.data[CONF_VERIFY_TLS],
                        CONF_INSTANCE_NAME: self.data[CONF_INSTANCE_NAME],
                    }
                    if (port := self.data.get(CONF_LOOM_PORT)) is not None:
                        self._loom_discovery[CONF_LOOM_PORT] = port
                    # The form was opened for an announced daemon and still names it.
                    if (instance_id := announced.get(CONF_LOOM_INSTANCE_ID)) and all(
                        announced.get(key) == self._loom_discovery.get(key) for key in (CONF_HOST, CONF_LOOM_PORT)
                    ):
                        self._loom_discovery[CONF_LOOM_INSTANCE_ID] = instance_id
                    self._loom_ccus = ccus
                    return await self.async_step_loom_select_ccu()
        return self.async_show_form(
            step_id="loom_credentials",
            data_schema=get_loom_credentials_schema(data=form_data, offer=offer),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_loom_discovery_confirm(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Wait for the user before an announced daemon is contacted."""
        if user_input is not None:
            return await self.async_step_loom_token()
        self._set_confirm_only()
        disc = self._loom_discovery
        return self.async_show_form(
            step_id="loom_discovery_confirm",
            description_placeholders={
                CONF_NAME: disc[CONF_INSTANCE_NAME],
                "address": f"{disc[CONF_HOST]}:{disc[CONF_LOOM_PORT]}",
            },
        )

    async def async_step_loom_move(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Confirm moving a loom entry to the address its daemon announced."""
        move = self._loom_move
        entry = self.hass.config_entries.async_get_entry(move["entry_id"]) if move else None
        if move is None or entry is None:
            return self.async_abort(reason="invalid_discovery_info")
        if user_input is None:
            self._set_confirm_only()
            return self.async_show_form(
                step_id="loom_move",
                description_placeholders={
                    "name": entry.title,
                    "serial": entry.unique_id or "unknown",
                    "old": f"{entry.data.get(CONF_HOST)}:{entry.data.get(CONF_LOOM_PORT)}",
                    "new": f"{move[CONF_HOST]}:{move[CONF_LOOM_PORT]}",
                },
            )
        data = {**entry.data, CONF_HOST: move[CONF_HOST], CONF_LOOM_PORT: move[CONF_LOOM_PORT]}
        if move[CONF_LOOM_INSTANCE_ID]:
            data[CONF_LOOM_INSTANCE_ID] = move[CONF_LOOM_INSTANCE_ID]
        self._async_update_entry_and_reload(entry=entry, data=data)
        return self.async_abort(reason="loom_moved")

    async def async_step_loom_other_ccu(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Confirm connecting a loom entry to a daemon that does not serve the entry's CCU."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None or self._loom_other_ccu is None:
            return self.async_abort(reason="reconfigure_failed")
        if user_input is None:
            return self.async_show_form(
                step_id="loom_other_ccu",
                data_schema=vol.Schema({}),
                description_placeholders=_other_ccu_placeholders(entry=entry, ccus=self._loom_other_ccu["ccus"]),
            )
        return self._async_update_reload_and_abort_entry(
            entry=entry, data=self._loom_other_ccu["data"], reason=self._loom_other_ccu["reason"]
        )

    async def async_step_loom_pair(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Pair with the daemon or the openccu-lite box: show the code, wait for approval.

        With the daemon, its administrator types the displayed code on its
        tokens panel (the daemon's ADR 0076). With the box, the box's
        administrator compares the code on the box's status page and approves
        a token for the add-on's pages (openccu-lite 1.0.0-dev.36). Either
        approved token then re-enters the origin step exactly as a pasted one
        would.
        """
        del user_input
        if self._pair_kind == "box":
            return await self._async_step_box_pair()
        from openccu_loom_client import (  # noqa: PLC0415 - config flow renders without the package
            LoomPairingNotLocalError,
            LoomPairingOffError,
            PairingFingerprintMismatchError,
            start_pairing,
        )
        from openccu_loom_client.exceptions import BaseLoomException  # noqa: PLC0415

        if self._pair_task is None:
            conn = self._pair_connection()
            integration = await async_get_integration(self.hass, DOMAIN)
            try:
                self._pair_session = await start_pairing(
                    host=conn["host"],
                    port=int(conn["port"]) if conn["port"] is not None else None,
                    tls=conn["tls"],
                    verify_tls=conn["verify_tls"],
                    **({"base_path": conn["base_path"]} if conn["base_path"] else {}),
                    app="homematicip_local",
                    app_version=str(integration.version or ""),
                    instance=self.hass.config.location_name or "",
                    role="operator",
                    purpose="Home Assistant device control",
                )
            except LoomPairingOffError:
                return await self._pair_return_to_origin(error_key="pairing_off")
            except LoomPairingNotLocalError:
                return await self._pair_return_to_origin(error_key="pairing_not_local")
            except PairingFingerprintMismatchError:
                return await self._pair_return_to_origin(error_key="pairing_mismatch")
            except BaseLoomException:
                return await self._pair_return_to_origin(error_key="cannot_connect")
            self._pair_task = self.hass.async_create_task(self._pair_session.wait())

        if not self._pair_task.done():
            return self.async_show_progress(
                step_id="loom_pair",
                progress_action="loom_pairing",
                progress_task=self._pair_task,
                description_placeholders={
                    "code": self._pair_session.code,
                    CONF_HOST: self._pair_connection()["host"],
                },
            )
        return self.async_show_progress_done(next_step_id="loom_pair_done")

    async def async_step_loom_pair_done(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Evaluate the pairing outcome and re-enter the origin step."""
        del user_input
        from openccu_loom_client.exceptions import BaseLoomException  # noqa: PLC0415

        task, self._pair_task = self._pair_task, None
        self._pair_session = None
        try:
            result = task.result() if task is not None else None
        except BaseLoomException:
            return await self._pair_return_to_origin(error_key="cannot_connect")
        if result is None or result.state != "approved" or not result.token:
            key = "pairing_expired" if result is not None and result.state == "expired" else "pairing_rejected"
            return await self._pair_return_to_origin(error_key=key)
        if self._pair_origin == "reauth":
            return await self._async_finish_box_reauth(box_token=result.token)
        pending = dict(self._pair_pending_input or {})
        if self._pair_kind == "box":
            pending[CONF_LOOM_BOX_TOKEN] = result.token
        else:
            pending[CONF_LOOM_TOKEN] = result.token
        pending[CONF_LOOM_PAIR] = False
        self._pair_pending_input = None
        if self._pair_origin == "loom_token":
            return await self.async_step_loom_token(pending)
        if self._pair_origin == "reauth_loom":
            return await self.async_step_reauth_loom(pending)
        return await self.async_step_loom_credentials(pending)

    async def async_step_loom_pick(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Pick a discovered openccu-loom daemon (or choose manual entry).

        Shown for a single found daemon too: the manual form is the only way to
        a daemon that does not announce itself and to the certificate switch.
        """
        daemons = self._loom_discovered_daemons
        if user_input is not None:
            choice = user_input[CONF_LOOM_DAEMON]
            if choice == LOOM_MANUAL_DAEMON:
                self._loom_skip_browse = True
                return await self.async_step_loom()
            self._loom_discovery = next(d for d in daemons if _loom_daemon_key(d) == choice)
            self._loom_offer = None
            return await self.async_step_loom_token()
        options = [
            SelectOptionDict(
                value=_loom_daemon_key(d),
                label=f"{d[CONF_INSTANCE_NAME]} ({d[CONF_HOST]}:{d[CONF_LOOM_PORT]})",
            )
            for d in daemons
        ]
        options.append(SelectOptionDict(value=LOOM_MANUAL_DAEMON, label="Manual entry"))
        return self.async_show_form(
            step_id="loom_pick",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_LOOM_DAEMON): SelectSelector(
                        SelectSelectorConfig(
                            options=options, mode=SelectSelectorMode.DROPDOWN, translation_key=CONF_LOOM_DAEMON
                        )
                    )
                }
            ),
        )

    async def async_step_loom_select_ccu(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Pick which CCU served by the discovered daemon to add."""
        ccus = self._loom_ccus
        if len(ccus) == 1:
            return await self._async_create_loom_entry(ccus[0])
        if user_input is not None:
            # The SelectSelector restricts input to a valid serial.
            chosen = next(c for c in ccus if c["serial"] == user_input[CONF_LOOM_CCU])
            return await self._async_create_loom_entry(chosen)
        options = [SelectOptionDict(value=c["serial"], label=f"{c['name']} ({c['serial']})") for c in ccus]
        return self.async_show_form(
            step_id="loom_select_ccu",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_LOOM_CCU): SelectSelector(
                        SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN)
                    )
                }
            ),
        )

    async def async_step_loom_token(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Collect the credential a discovered daemon offers, then list its CCUs."""
        errors: dict[str, str] = {}
        disc = self._loom_discovery
        if self._loom_offer is None:
            try:
                self._loom_offer = await self._async_discovered_loom_offer()
            except LoomCertificateError:
                return await self._async_open_manual_loom_form(error_key="loom_certificate")
        offer = self._loom_offer
        description_placeholders: dict[str, str] = {
            CONF_NAME: disc.get(CONF_INSTANCE_NAME, ""),
            CONF_HOST: disc.get(CONF_HOST, ""),
            "address": _loom_address(data=disc, offer=offer),
            "invalid_items": "",
        }
        if self._pair_error_key is not None:
            errors["base"], self._pair_error_key = self._pair_error_key, None
        if not offer.can_authenticate:
            errors["base"] = "loom_no_supported_login"
            user_input = None
        box = _loom_box_data(user_input=user_input, offer=offer) if user_input is not None else {}
        form_error = (
            _loom_form_error(user_input=user_input, offer=offer, tls=disc[CONF_TLS]) if user_input is not None else None
        )
        if form_error is not None:
            errors["base"] = form_error
        elif user_input is not None:
            token = user_input.get(CONF_LOOM_TOKEN) or ""
            # Kept so a failed pairing re-renders the form with the confirmation.
            disc[CONF_LOOM_ALLOW_UNENCRYPTED] = bool(user_input.get(CONF_LOOM_ALLOW_UNENCRYPTED))
            self._loom_enable_sub_devices = user_input.get(CONF_ENABLE_SUB_DEVICES, DEFAULT_LOOM_ENABLE_SUB_DEVICES)
            if _loom_box_selected(user_input=user_input, offer=offer) and not box:
                # Kept so a failed pairing re-renders the form with the switch on.
                self._loom_discovery[CONF_LOOM_BOX] = True
                return await self._async_start_pairing(kind="box", origin="loom_token", user_input=user_input)
            if not token and not box and user_input.get(CONF_LOOM_PAIR):
                return await self._async_start_pairing(kind="daemon", origin="loom_token", user_input=user_input)
            try:
                ccus = await _async_loom_list_ccus(
                    self.hass,
                    host=disc[CONF_HOST],
                    port=disc.get(CONF_LOOM_PORT),
                    tls=disc[CONF_TLS],
                    verify_tls=disc.get(CONF_VERIFY_TLS, True),
                    token=token,
                    base_path=disc.get(CONF_LOOM_BASE_PATH),
                    box=box,
                )
            except AuthFailure:
                errors["base"] = "invalid_auth"
            except _loom_incompatible_version_error():
                # Must precede BaseHomematicException, which it subclasses.
                errors["base"] = "incompatible_version"
                description_placeholders["invalid_items"] = disc[CONF_HOST]
            except BaseHomematicException as exc:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = (exc.args[0] if exc.args else "") or disc[CONF_HOST]
            else:
                if not ccus:
                    errors["base"] = "no_ccus"
                else:
                    self._loom_token = token
                    self._loom_box = box
                    self._loom_ccus = ccus
                    return await self.async_step_loom_select_ccu()
        return self.async_show_form(
            step_id="loom_token",
            data_schema=get_loom_token_schema(data={**disc, **(user_input or {})}, offer=offer),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_port_config(
        self,
        port_input: ConfigType | None = None,
    ) -> ConfigFlowResult:
        """Handle port configuration step (shown on validation error or advanced config)."""
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {
            "invalid_items": "",
            "error_detail": "",
            "retry_hint": "",
        }

        if port_input is not None:
            _update_port_config_input(data=self.data, port_input=port_input)

            # Validate configuration with updated ports
            try:
                await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id="validate"
                )
                # Validation successful - proceed to finish or advanced config
                return await self.async_step_finish_or_configure()
            except AuthFailure:
                errors["base"] = "invalid_auth"
                description_placeholders["invalid_items"] = self.data.get(CONF_HOST, "")
            except InvalidConfig as ic:
                errors["base"] = "invalid_config"
                description_placeholders["invalid_items"] = str(ic)
            except NoConnectionException as exc:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = str(exc) or self.data.get(CONF_HOST, "")
            except BaseHomematicException as bhe:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = bhe.args[0] if bhe.args else self.data.get(CONF_HOST, "")

        # Show validation error from interface step if present
        if not errors and hasattr(self, "_validation_error") and self._validation_error:
            errors["base"] = "cannot_connect"
            description_placeholders["invalid_items"] = self._validation_error
            description_placeholders["error_detail"] = (
                "Default ports did not work. Please adjust the port configuration below."
            )
            description_placeholders["retry_hint"] = (
                "Check if your CCU uses non-standard ports or if a firewall blocks the connection."
            )
            self._validation_error = None

        # Add TLS status info to placeholders
        tls_enabled = self.data.get(CONF_TLS, False)
        description_placeholders["tls_status"] = "enabled" if tls_enabled else "disabled"

        return self.async_show_form(
            step_id="port_config",
            data_schema=get_port_config_schema(data=self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_reauth(self, entry_data: ConfigType) -> ConfigFlowResult:
        """Handle reauthorization request when credentials become invalid."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reauth_failed")

        # Store entry data for use in confirm step
        self.data = dict(entry.data)

        # Set title placeholders for flow title display
        self.context["title_placeholders"] = {
            CONF_NAME: self.data.get(CONF_INSTANCE_NAME, ""),
            CONF_HOST: self.data.get(CONF_HOST, ""),
            CONF_BACKEND: _get_backend_title(backend=self.data.get(CONF_BACKEND)),
        }

        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle reauthorization confirmation - prompt for new credentials."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reauth_failed")
        if _is_loom_box_entry(data=self.data):
            return await self.async_step_reauth_loom_box()
        if self.data.get(CONF_BACKEND) == BACKEND_LOOM:
            return await self.async_step_reauth_loom()

        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = _get_step_placeholders(STEP_REAUTH, TOTAL_STEPS_REAUTH)
        description_placeholders["host"] = self.data.get(CONF_HOST, "")

        if user_input is not None:
            # Update credentials in stored data
            self.data[CONF_USERNAME] = user_input[CONF_USERNAME]
            if password := user_input.get(CONF_PASSWORD):
                self.data[CONF_PASSWORD] = password

            # Validate new credentials
            try:
                await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id=entry.entry_id
                )
                # Validation successful - update entry and finish
                return self._async_update_reload_and_abort_entry(
                    entry=entry, data=self.data, reason="reauth_successful"
                )
            except AuthFailure:
                errors["base"] = "invalid_auth"
                description_placeholders["invalid_items"] = self.data.get(CONF_HOST, "")
                description_placeholders["error_detail"] = ""
                description_placeholders["retry_hint"] = _get_retry_hint("invalid_auth")
            except NoConnectionException as exc:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = str(exc) or self.data.get(CONF_HOST, "")
                description_placeholders["error_detail"] = ""
                description_placeholders["retry_hint"] = _get_retry_hint("cannot_connect")
            except ValidationException as ve:
                errors["base"] = "invalid_config"
                description_placeholders["invalid_items"] = str(ve) or self.data.get(CONF_HOST, "")
                description_placeholders["error_detail"] = ""
                description_placeholders["retry_hint"] = _get_retry_hint("invalid_config")
            except BaseHomematicException as bhe:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = bhe.args[0] if bhe.args else self.data.get(CONF_HOST, "")
                description_placeholders["error_detail"] = ""
                description_placeholders["retry_hint"] = _get_retry_hint("cannot_connect")

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=get_reauth_schema(self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_reauth_loom(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Sign a loom entry that reaches the daemon directly in again.

        The daemon is asked once which sign-in it offers: a new token, pairing,
        or both. A daemon that does not describe itself — or does not answer
        an anonymous probe — gets both. An openccu-lite box answering instead
        routes to the box pairing. A paired token re-enters this step exactly
        as a pasted one.
        """
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reauth_failed")
        if self._loom_offer is None:
            self._loom_offer = await self._async_reauth_loom_offer()
        offer = self._loom_offer
        if offer.mode is LoomLoginMode.BOX:
            return await self.async_step_reauth_loom_box()

        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {
            CONF_HOST: self.data.get(CONF_HOST, ""),
            "invalid_items": "",
            "error_detail": "",
            "retry_hint": "",
        }
        if self._pair_error_key is not None:
            errors["base"], self._pair_error_key = self._pair_error_key, None
        if not offer.can_authenticate:
            errors["base"] = "loom_no_supported_login"
            user_input = None
        if user_input is not None:
            if token := user_input.get(CONF_LOOM_TOKEN):
                data = {**self.data, CONF_LOOM_TOKEN: token}
                check = await _async_check_loom_connection(hass=self.hass, entry=entry, data=data)
                if check.failure is None:
                    return await self._async_finish_loom_entry(
                        entry=entry, data=data, check=check, reason="reauth_successful"
                    )
                errors["base"], description_placeholders["invalid_items"] = check.failure
            elif user_input.get(CONF_LOOM_PAIR) and offer.daemon_pairing:
                return await self._async_start_pairing(kind="daemon", origin="reauth_loom", user_input=user_input)
            else:
                errors["base"] = "loom_no_credential"
        # The daemon's own sign-in only: the box switch of the setup forms has
        # no place here, a box answering the probe went to the box pairing.
        fields: dict[vol.Marker, Any] = {}
        if offer.daemon_token:
            fields[vol.Optional(CONF_LOOM_TOKEN, default="")] = PASSWORD_SELECTOR
        if offer.daemon_pairing:
            fields[vol.Required(CONF_LOOM_PAIR, default=False)] = BOOLEAN_SELECTOR
        return self.async_show_form(
            step_id="reauth_loom",
            data_schema=vol.Schema(fields),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_reauth_loom_box(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Pair with the openccu-lite box again for a token that opens its gate.

        Reached when the box refused the entry's box token, and for an entry
        from an earlier release that still holds a box web account instead of
        a token. Confirming starts the box pairing; a failed pairing returns
        here with its error.
        """
        errors: dict[str, str] = {}
        if self._pair_error_key is not None:
            errors["base"], self._pair_error_key = self._pair_error_key, None
        elif user_input is not None:
            return await self._async_start_pairing(kind="box", origin="reauth", user_input={})
        return self.async_show_form(
            step_id="reauth_loom_box",
            data_schema=vol.Schema({}),
            errors=errors,
            description_placeholders={CONF_HOST: self.data.get(CONF_HOST, "")},
        )

    async def async_step_reconfigure(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle reconfiguration of the integration - step 1: connection settings."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reconfigure_failed")

        # Set title placeholders for flow title display
        self.context["title_placeholders"] = {
            CONF_NAME: entry.data.get(CONF_INSTANCE_NAME, ""),
            CONF_HOST: entry.data.get(CONF_HOST, ""),
            CONF_BACKEND: _get_backend_title(backend=entry.data.get(CONF_BACKEND)),
        }
        if entry.data.get(CONF_BACKEND) == BACKEND_LOOM:
            return await self.async_step_reconfigure_loom()

        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = _get_step_placeholders(STEP_RECONFIGURE, TOTAL_STEPS_RECONFIGURE)

        # Check for errors from interface step (auth failure redirects here)
        if self._detection_error:
            errors["base"] = self._detection_error
            description_placeholders["invalid_items"] = self._detection_error_detail or self.data.get(CONF_HOST, "")
            description_placeholders["error_detail"] = self._detection_error_detail or ""
            description_placeholders["retry_hint"] = _get_retry_hint(self._detection_error)
            self._detection_error = None
            self._detection_error_detail = None

        if user_input is not None:
            # Store connection data and proceed to interface step
            self.data = dict(entry.data)
            self.data[CONF_HOST] = user_input[CONF_HOST]
            self.data[CONF_USERNAME] = user_input[CONF_USERNAME]
            if password := user_input.get(CONF_PASSWORD):
                self.data[CONF_PASSWORD] = password
            return await self.async_step_reconfigure_interface()

        # Use existing data if available (for returning with errors), otherwise entry data
        schema_data = self.data or dict(entry.data)

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=get_reconfigure_schema(schema_data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_reconfigure_interface(self, interface_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle reconfiguration - step 2: TLS and interface settings (same semantics as config flow)."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reconfigure_failed")

        if interface_input is not None and CONF_ENABLE_HMIP_RF in interface_input:
            # Use simplified update function (automatic ports based on TLS)
            _update_tls_interfaces_input(data=self.data, interface_input=interface_input)

            # Check if user wants to configure custom ports
            if interface_input.get(CONF_CUSTOM_PORT_CONFIG, False):
                _LOGGER.debug("Reconfigure: User requested custom port configuration")
                return await self.async_step_reconfigure_port_config()

            # User didn't request custom ports - validate with defaults
            try:
                system_information = await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id=entry.entry_id
                )
                # Validation successful - finish reconfiguration
                return await self._async_finish_ccu_reconfigure(entry=entry, system_information=system_information)
            except AuthFailure:
                # Auth errors should go back to reconfigure step
                _LOGGER.debug("Reconfigure: Authentication failed, returning to reconfigure step")
                self._detection_error = "invalid_auth"
                self._detection_error_detail = self.data.get(CONF_HOST, "")
                return await self.async_step_reconfigure()
            except (NoConnectionException, InvalidConfig, BaseHomematicException) as ex:
                # Connection/config errors - show port configuration
                _LOGGER.debug("Reconfigure: Validation failed with default ports, showing port config: %s", ex)
                self._validation_error = str(ex) or self.data.get(CONF_HOST, "")
                return await self.async_step_reconfigure_port_config()

        return self.async_show_form(
            step_id="reconfigure_interface",
            data_schema=get_tls_interfaces_schema(data=self.data),
            description_placeholders=_get_step_placeholders(STEP_RECONFIGURE_TLS, TOTAL_STEPS_RECONFIGURE),
        )

    async def async_step_reconfigure_loom(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Reconfigure a loom entry's daemon connection (host, port, TLS, the entry's credential).

        The same form and merge as the options flow's connection step: a box
        entry edits its box token, any other entry its daemon token, and an
        emptied box token keeps the stored box credential.
        """
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reconfigure_failed")
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {CONF_HOST: entry.data.get(CONF_HOST, ""), "invalid_items": ""}
        form_data: ConfigType = dict(entry.data)
        if user_input is not None:
            form_data = _merge_loom_connection_input(data=dict(entry.data), user_input=user_input)
            check = await _async_check_loom_connection(hass=self.hass, entry=entry, data=form_data)
            if check.failure is None:
                return await self._async_finish_loom_entry(
                    entry=entry, data=form_data, check=check, reason="reconfigure_successful"
                )
            errors["base"], description_placeholders["invalid_items"] = check.failure
        return self.async_show_form(
            step_id="reconfigure_loom",
            data_schema=get_loom_options_schema(data=form_data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_reconfigure_move(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Confirm moving a CCU entry onto a system with another serial (new hardware).

        The reconfigured connection reached a CCU whose serial is not the
        entry's. Confirming keeps the entry — entities, history, areas and
        automations — and moves it there: the central-id slot of every hub,
        program, system-variable and virtual-remote key is rewritten onto the
        new serial, the entry's unique_id follows, and the entry reloads.
        """
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None or self._move_serial is None:
            return self.async_abort(reason="reconfigure_failed")
        new_serial = self._move_serial
        if user_input is not None:
            await _async_move_ccu_entry(hass=self.hass, entry=entry, new_serial=new_serial, data=self.data)
            return self.async_abort(reason="reconfigure_moved")
        return self.async_show_form(
            step_id="reconfigure_move",
            description_placeholders={
                CONF_NAME: entry.data.get(CONF_INSTANCE_NAME, ""),
                "old_serial": entry.unique_id or "",
                "new_serial": new_serial,
            },
        )

    async def async_step_reconfigure_port_config(self, port_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle reconfiguration - port configuration (shown on request or validation error)."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reconfigure_failed")

        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {
            "invalid_items": "",
            "error_detail": "",
            "retry_hint": "",
        }

        if port_input is not None:
            _update_port_config_input(data=self.data, port_input=port_input)

            # Validate configuration with updated ports
            try:
                system_information = await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id=entry.entry_id
                )
                # Validation successful - finish reconfiguration
                return await self._async_finish_ccu_reconfigure(entry=entry, system_information=system_information)
            except AuthFailure:
                errors["base"] = "invalid_auth"
                description_placeholders["invalid_items"] = self.data.get(CONF_HOST, "")
            except InvalidConfig as ic:
                errors["base"] = "invalid_config"
                description_placeholders["invalid_items"] = str(ic)
            except NoConnectionException as exc:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = str(exc) or self.data.get(CONF_HOST, "")
            except BaseHomematicException as bhe:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = bhe.args[0] if bhe.args else self.data.get(CONF_HOST, "")

        # Show validation error from interface step if present
        if not errors and hasattr(self, "_validation_error") and self._validation_error:
            errors["base"] = "cannot_connect"
            description_placeholders["invalid_items"] = self._validation_error
            description_placeholders["error_detail"] = (
                "Default ports did not work. Please adjust the port configuration below."
            )
            description_placeholders["retry_hint"] = (
                "Check if your CCU uses non-standard ports or if a firewall blocks the connection."
            )
            self._validation_error = None

        # Add TLS status info to placeholders
        tls_enabled = self.data.get(CONF_TLS, False)
        description_placeholders["tls_status"] = "enabled" if tls_enabled else "disabled"

        return self.async_show_form(
            step_id="reconfigure_port_config",
            data_schema=get_port_config_schema(data=self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_ssdp(self, discovery_info: ssdp.SsdpServiceInfo) -> ConfigFlowResult:
        """Handle a discovered Homematic CCU."""
        _LOGGER.debug("Homematic(IP) Local for OpenCCU SSDP discovery %s", pformat(discovery_info))
        instance_name = _get_instance_name(friendly_name=discovery_info.upnp.get("friendlyName")) or "OpenCCU"
        serial = _get_serial(model_description=discovery_info.upnp.get("modelDescription"))

        host = cast(str, urlparse(discovery_info.ssdp_location).hostname)
        if self._async_too_many_discoveries(source=SOURCE_SSDP):
            return self.async_abort(reason="too_many_discoveries")
        # Without a serial the address stands in, so that one system gets one card.
        await self.async_set_unique_id(serial or f"ccu-{host}")

        self._abort_if_unique_id_configured(
            updates={},
            error="already_configured",
            description_placeholders={"serial": serial or "unknown"},
        )

        instance_name = get_free_instance_name(hass=self.hass, instance_name=instance_name)
        self.data = {CONF_INSTANCE_NAME: instance_name, CONF_HOST: host}
        self.context["title_placeholders"] = {
            CONF_NAME: instance_name,
            CONF_HOST: host,
            CONF_BACKEND: _get_backend_title(backend=BACKEND_CCU),
        }
        return await self.async_step_user()

    async def async_step_user(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Pick the backend: direct CCU (aiohomematic) or openccu-loom daemon.

        Discovery and re-entry that already carry CCU data skip straight
        to the central step. A fresh user-initiated setup always gets the
        backend menu: a daemon that cannot announce itself over mDNS (Home
        Assistant in a Docker bridge network) must still be reachable
        through the loom backend's manual form.
        """
        if user_input is not None or self.data.get(CONF_HOST):
            return await self.async_step_central(user_input=user_input)
        return self.async_show_menu(step_id="user", menu_options=["central", "loom"])

    async def async_step_zeroconf(self, discovery_info: ZeroconfServiceInfo) -> ConfigFlowResult:
        """Handle an openccu-loom daemon discovered via mDNS.

        Daemons that announce their served CCU serials (TXT key ``ccus``)
        are deduplicated per CCU: when a configured loom entry's CCU is
        announced at another host/port, the flow asks before the entry moves
        there (an announcement is unauthenticated), and the card is suppressed once every
        announced CCU is set up on the loom backend. A serial configured on
        the direct-CCU backend keeps the card as the discovery path to the
        in-place backend switch. Pre-``ccus`` daemons fall back to a
        host/port match against existing loom entries.
        """
        host = discovery_info.host
        port = discovery_info.port
        if not host or not port:
            return self.async_abort(reason="invalid_discovery_info")
        from openccu_loom_client import parse_txt_record  # noqa: PLC0415

        discovery = _loom_discovery_data(
            host=host, port=port, name=discovery_info.name, properties=discovery_info.properties
        )
        if discovery is None:
            return self.async_abort(reason="invalid_discovery_info")
        txt = parse_txt_record(properties=discovery_info.properties)
        instance = discovery[CONF_INSTANCE_NAME]
        loom_entries = [
            entry
            for entry in self._async_current_entries(include_ignore=False)
            if entry.data.get(CONF_BACKEND) == BACKEND_LOOM
        ]
        announced_id = _announced_instance_id(txt_id=txt.instance_id)
        if announced_serials := list(txt.ccus):
            entries_by_serial = {entry.unique_id: entry for entry in loom_entries if entry.unique_id}
            # A loom entry is keyed on its central's key anchor, which a central
            # that moved to new hardware announces in ``keys`` beside its new
            # live serial — so both lists identify configured centrals.
            announced_identities = [*announced_serials, *(k for k in txt.keys if k not in announced_serials)]
            matched = [entries_by_serial[s] for s in announced_identities if s in entries_by_serial]
            for entry in matched:
                if entry.data.get(CONF_HOST) == host and entry.data.get(CONF_LOOM_PORT) == port:
                    continue
                stored_id = entry.data.get(CONF_LOOM_INSTANCE_ID)
                if stored_id and stored_id != announced_id:
                    # Another daemon serving the same CCU (a second
                    # installation, a test build): not the entry's daemon.
                    continue
                # The entry's daemon at a new address — or a daemon the entry
                # cannot tell from its own. An mDNS announcement is
                # unauthenticated and its id public, so the entry never
                # follows on its own: switching sends the entry's token to
                # that address. The operator confirms.
                return await self._async_offer_loom_move(
                    entry=entry, host=host, port=port, instance_id=announced_id, instance=instance
                )
            if len(matched) >= len(announced_serials):
                # Every announced CCU is already set up on the loom backend. The
                # record does not pair an anchor with its live serial, so this
                # counts: each central announces one live serial and at most one
                # anchor, and an entry carries one of the two as its unique_id.
                return self.async_abort(
                    reason="already_configured",
                    description_placeholders={"serial": ", ".join(announced_serials)},
                )
        else:
            # Pre-`ccus` daemons: best-effort dedup on the daemon endpoint.
            for entry in loom_entries:
                if entry.data.get(CONF_HOST) == host and entry.data.get(CONF_LOOM_PORT) == port:
                    return self.async_abort(
                        reason="already_configured",
                        description_placeholders={"serial": entry.unique_id or "unknown"},
                    )
        # Dedup repeat announcements of the same daemon; per-CCU dedup (the
        # entry's serial) happens above and in the CCU-selection step. Loom
        # entries are keyed on a serial, so the only entry this id can name is
        # the one Home Assistant creates when the user ignores the card.
        await self.async_set_unique_id(f"loom-daemon-{host}-{port}")
        self._abort_if_unique_id_configured(
            error="already_configured",
            description_placeholders={"serial": ", ".join(txt.ccus) or "unknown"},
        )
        if self._async_too_many_discoveries(source=SOURCE_ZEROCONF):
            return self.async_abort(reason="too_many_discoveries")
        self._loom_discovery = discovery
        if announced_id:
            self._loom_discovery[CONF_LOOM_INSTANCE_ID] = announced_id
        self._loom_offer = None
        self.context["title_placeholders"] = {
            CONF_NAME: instance,
            CONF_HOST: host,
            CONF_BACKEND: _get_backend_title(backend=BACKEND_LOOM),
        }
        return await self.async_step_loom_discovery_confirm()

    def _apply_detected_interfaces(self) -> None:
        """Apply detected interfaces to config data."""
        if not self._detection_result:
            return

        # Use TLS setting from data (already computed from detection result)
        use_tls = self.data.get(CONF_TLS, False)
        interfaces: dict[Interface, dict[str, Any]] = {}

        for interface in self._detection_result.available_interfaces:
            if default_port := get_interface_default_port(interface=interface, tls=use_tls):
                interface_config: dict[str, Any] = {CONF_PORT: default_port}
                # Add path for VirtualDevices
                if interface == Interface.VIRTUAL_DEVICES:
                    interface_config[CONF_PATH] = IF_VIRTUAL_DEVICES_PATH
                interfaces[interface] = interface_config

        self.data[CONF_INTERFACE] = interfaces

    @callback
    def _async_abort_daemon_discovery_flows(self) -> None:
        """Abort lingering mDNS discovery cards for the daemon in use.

        A passively discovered card stays in progress when the same daemon
        is set up through another path (active browse, manual form); once
        the CCU decision is made in :meth:`_async_create_loom_entry`, such
        cards are stale.
        """
        disc = self._loom_discovery
        daemon_unique_id = f"loom-daemon-{disc.get(CONF_HOST)}-{disc.get(CONF_LOOM_PORT)}"
        for flow in self._async_in_progress(include_uninitialized=True):
            if flow["context"].get("unique_id") == daemon_unique_id:
                self.hass.config_entries.flow.async_abort(flow["flow_id"])

    @callback
    def _async_configured_entry(self, *, serial: str | None) -> ConfigEntry | None:
        """
        Return the entry that is set up for the CCU serial.

        A discovery the user ignored is stored as an entry with the same
        unique_id and without data. It is no setup of the CCU, and
        async_set_unique_id would return it, even beside the real entry.
        """
        if serial is None:
            return None
        return next(
            (entry for entry in self._async_current_entries(include_ignore=False) if entry.unique_id == serial),
            None,
        )

    async def _async_create_loom_entry(self, ccu: dict[str, Any]) -> ConfigFlowResult:
        """Create the config entry for the chosen CCU on a discovered daemon.

        A serial already configured on the direct-CCU backend is switched
        to the loom backend in place after the user confirmed it: the
        existing entry keeps its entry_id, instance name and advanced config
        (incl. sub_devices_enabled), so entities and history survive the switch.
        """
        disc = self._loom_discovery
        # A central that moved to hardware with another serial keeps the serial
        # it started with as key anchor (daemon api 20.3.0). An entry keyed on
        # that anchor — the CCU entry of the system before the move — is the one
        # to switch, and it keeps its unique_id: the loom client fills the
        # central-id slot of the hub keys from it. Otherwise the entry is keyed on
        # the live serial, as the direct-CCU setup and SSDP discovery key theirs.
        serial = ccu["serial"]
        anchor = ccu.get("key_serial")
        if anchor and anchor != serial and self._async_configured_entry(serial=anchor) is not None:
            serial = anchor
        # A concurrent CCU discovery (e.g. SSDP) may hold an in-progress flow
        # with this serial; we have already committed to the loom backend here,
        # so do not abort our own flow. Finishing the flow below auto-aborts
        # the now-redundant discovery card.
        await self.async_set_unique_id(serial, raise_on_progress=False)
        existing_entry = self._async_configured_entry(serial=serial)
        # The daemon's discovery card is stale in every outcome below.
        self._async_abort_daemon_discovery_flows()
        instance_name = self._loom_instance_name or ccu["name"]
        data: ConfigType = {
            CONF_BACKEND: BACKEND_LOOM,
            CONF_INSTANCE_NAME: instance_name,
            CONF_HOST: disc[CONF_HOST],
            CONF_TLS: disc[CONF_TLS],
            CONF_VERIFY_TLS: disc.get(CONF_VERIFY_TLS, True),
            CONF_ADVANCED_CONFIG: {CONF_ENABLE_SUB_DEVICES: self._loom_enable_sub_devices},
        }
        # mDNS always advertises a port; the manual form may leave it blank
        # (the loom client applies its TLS-dependent default at runtime).
        if (port := disc.get(CONF_LOOM_PORT)) is not None:
            data[CONF_LOOM_PORT] = int(port)
        if self._loom_token:
            data[CONF_LOOM_TOKEN] = self._loom_token
        if instance_id := disc.get(CONF_LOOM_INSTANCE_ID):
            data[CONF_LOOM_INSTANCE_ID] = instance_id
        data.update(self._loom_box)
        if existing_entry is not None:
            if existing_entry.data.get(CONF_BACKEND, BACKEND_CCU) == BACKEND_LOOM:
                return self.async_abort(
                    reason="already_configured",
                    description_placeholders={"serial": serial or "unknown"},
                )
            # The entry of the other backend is switched in place, once the user agrees.
            self._backend_switch = {"entry_id": existing_entry.entry_id, "data": data}
            return await self.async_step_backend_switch()
        # Two entries with one name would share the central's device and files.
        instance_name = get_free_instance_name(hass=self.hass, instance_name=instance_name)
        data[CONF_INSTANCE_NAME] = instance_name
        return self.async_create_entry(title=instance_name, data=data)

    async def _async_discovered_loom_offer(self) -> LoomLoginOffer:
        """Return the login offer for the discovered daemon in ``self._loom_discovery``.

        The daemon's own answer is the authority; on an openccu-lite box the
        daemon's port is closed, and the box's web server answers instead —
        asked only when the record says the daemon runs on a box, since any
        redirect on another host's port 80 reads as a box gate. Both are asked
        over HTTPS first, and the scheme that answered becomes the flow's TLS
        setting. When nothing answers, the mDNS record's self-description
        stands in. A rejected certificate raises :class:`LoomCertificateError`.
        """
        from openccu_loom_client.exceptions import BaseLoomException  # noqa: PLC0415

        disc = self._loom_discovery
        host = disc[CONF_HOST]
        daemon_port = disc.get(CONF_LOOM_PORT)
        # Same default as the discovered path's CCU listing: a discovered
        # daemon carries no verification setting, so its certificate is checked.
        verify_tls = disc.get(CONF_VERIFY_TLS, True)
        try:
            offer, disc[CONF_TLS] = await _async_probe_loom_offer_tls_first(
                host=host,
                port_for=lambda _tls: daemon_port,
                tls_required=disc[CONF_TLS],
                verify_tls=verify_tls,
                base_path=disc.get(CONF_LOOM_BASE_PATH) or DEFAULT_LOOM_BASE_PATH,
            )
        except BaseLoomException as exc:
            _LOGGER.debug("Loom probe of the daemon at %s failed: %s", host, exc)
        else:
            return offer
        if disc.get(CONF_LOOM_DEPLOY) != LOOM_DEPLOY_LITE_ADDON:
            return loom_login_offer(
                deployment_kind=disc.get(CONF_LOOM_DEPLOY),
                login_paths=frozenset(disc.get(CONF_LOOM_LOGIN_PATHS, ())),
                box_gate=False,
            )
        try:
            offer, disc[CONF_TLS] = await _async_probe_loom_offer_tls_first(
                host=host,
                port_for=lambda tls: _loom_box_probe_port(tls=tls),
                tls_required=disc[CONF_TLS],
                verify_tls=verify_tls,
                base_path=_loom_box_probe_base_path(),
            )
        except BaseLoomException as exc:
            _LOGGER.debug("Loom probe of %s failed, using its mDNS record: %s", host, exc)
        else:
            return offer
        return loom_login_offer(
            deployment_kind=disc.get(CONF_LOOM_DEPLOY),
            login_paths=frozenset(disc.get(CONF_LOOM_LOGIN_PATHS, ())),
            box_gate=False,
        )

    async def _async_finish_box_reauth(self, *, box_token: str) -> ConfigFlowResult:
        """Store the newly paired box token, drop any box web account, and reload.

        A daemon that does not answer right now keeps the paired token: setup
        retries with it.
        """
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        if entry is None:
            return self.async_abort(reason="reauth_failed")
        data = {key: value for key, value in self.data.items() if key not in LEGACY_LOOM_BOX_KEYS}
        data[CONF_LOOM_BOX_TOKEN] = box_token
        # The box token is the only credential behind the box.
        data.pop(CONF_LOOM_TOKEN, None)
        check = await _async_check_loom_connection(hass=self.hass, entry=entry, data=data)
        return await self._async_finish_loom_entry(entry=entry, data=data, check=check, reason="reauth_successful")

    async def _async_finish_ccu_reconfigure(
        self, *, entry: ConfigEntry, system_information: SystemInformation | None
    ) -> ConfigFlowResult:
        """Save a validated direct-CCU reconfiguration, or ask first when it reached another system.

        A serial that differs from the entry's is a move to new hardware and
        needs the user's confirmation (:meth:`async_step_reconfigure_move`);
        a serial another entry already carries is refused.
        """
        if (new_serial := _other_serial(entry=entry, system_information=system_information)) is None:
            return self._async_update_reload_and_abort_entry(
                entry=entry, data=self.data, reason="reconfigure_successful"
            )
        if _async_is_serial_taken(hass=self.hass, entry=entry, serial=new_serial):
            return self.async_abort(reason="already_configured", description_placeholders={"serial": new_serial})
        self._move_serial = new_serial
        return await self.async_step_reconfigure_move()

    async def _async_finish_loom_entry(
        self, *, entry: ConfigEntry, data: ConfigType, check: LoomConnectionCheck, reason: str
    ) -> ConfigFlowResult:
        """Save the changed connection of a loom entry, or ask first when the daemon does not serve its CCU."""
        if check.other_ccus is not None:
            self._loom_other_ccu = {"data": data, "ccus": check.other_ccus, "reason": reason}
            return await self.async_step_loom_other_ccu()
        return self._async_update_reload_and_abort_entry(entry=entry, data=data, reason=reason)

    async def _async_loom_credentials(
        self, *, user_input: ConfigType, box: dict[str, str], offer: LoomLoginOffer
    ) -> ConfigFlowResult | None:
        """Put the manual credentials form's credential into ``self.data``, or start the pairing that obtains it.

        Either pairing re-dispatches the credentials step with the obtained
        token, so validation stays a single code path; ``None`` means the
        credential is in place and the step goes on to validate.
        """
        if _loom_box_selected(user_input=user_input, offer=offer) and not box:
            # Through the box: pair with the box for the token that opens its
            # gate. The switch is kept so a failed pairing re-renders the form
            # with it on.
            self.data[CONF_LOOM_BOX] = True
            return await self._async_start_pairing(kind="box", origin="loom_credentials", user_input=user_input)
        self.data.update(box)
        if token := user_input.get(CONF_LOOM_TOKEN):
            self.data[CONF_LOOM_TOKEN] = token
        elif user_input.get(CONF_LOOM_PAIR) and not box:
            # Pair with the daemon instead of pasting a token.
            return await self._async_start_pairing(kind="daemon", origin="loom_credentials", user_input=user_input)
        return None

    async def _async_manual_loom_offer(self) -> LoomLoginOffer | None:
        """Return the login offer for the manually entered daemon, or ``None`` when nothing answered.

        Asks the daemon itself and, at the same time, the box path: the box's
        web server (443 / 80) with its ingress prefix, where an openccu-lite
        box's gate answers — on a box the daemon's own port is closed. The
        daemon's own answer wins whenever it gives one; the box path counts
        only when the daemon's port did not answer. Both are asked over HTTPS
        first; with the TLS switch on, only over HTTPS. The scheme that
        answered becomes the flow's TLS setting. A rejected certificate
        raises :class:`LoomCertificateError`.
        """
        from openccu_loom_client.exceptions import BaseLoomException  # noqa: PLC0415

        host = self.data[CONF_HOST]
        tls = self.data[CONF_TLS]
        verify_tls = self.data[CONF_VERIFY_TLS]
        daemon_port = self.data.get(CONF_LOOM_PORT)
        direct = asyncio.create_task(
            _async_probe_loom_offer_tls_first(
                host=host,
                port_for=lambda _tls: daemon_port,
                tls_required=tls,
                verify_tls=verify_tls,
                base_path=DEFAULT_LOOM_BASE_PATH,
            ),
            name="loom-probe-daemon",
        )
        box_path = asyncio.create_task(
            _async_probe_loom_offer_tls_first(
                host=host,
                port_for=lambda use_tls: _loom_box_probe_port(tls=use_tls),
                tls_required=tls,
                verify_tls=verify_tls,
                base_path=_loom_box_probe_base_path(),
            ),
            name="loom-probe-box-path",
        )
        try:
            try:
                offer, self.data[CONF_TLS] = await direct
            except BaseLoomException as exc:
                _LOGGER.debug("Loom probe of the daemon at %s failed, using the box path: %s", host, exc)
            else:
                return offer
            try:
                offer, self.data[CONF_TLS] = await box_path
            except BaseLoomException as exc:
                _LOGGER.debug("Loom probe through a box at %s failed: %s", host, exc)
            else:
                return offer
            return None
        finally:
            # The daemon answered (or the flow went away): the box path's answer is not needed.
            for task in (direct, box_path):
                if not task.done():
                    task.cancel()
            await asyncio.gather(direct, box_path, return_exceptions=True)

    async def _async_offer_loom_move(
        self, *, entry: ConfigEntry, host: str, port: int, instance_id: str | None, instance: str
    ) -> ConfigFlowResult:
        """Ask whether a configured loom entry should move to an announced address."""
        # One card per entry, however often the daemon re-announces.
        await self.async_set_unique_id(f"loom-move-{entry.entry_id}")
        self._abort_if_unique_id_configured()
        self._loom_move = {
            "entry_id": entry.entry_id,
            CONF_HOST: host,
            CONF_LOOM_PORT: port,
            CONF_LOOM_INSTANCE_ID: instance_id,
        }
        self.context["title_placeholders"] = {
            CONF_NAME: instance,
            CONF_HOST: host,
            CONF_BACKEND: _get_backend_title(backend=BACKEND_LOOM),
        }
        return await self.async_step_loom_move()

    async def _async_open_manual_loom_form(self, *, error_key: str) -> ConfigFlowResult:
        """Continue a discovered daemon on the manual form, where the certificate check can be changed."""
        disc = self._loom_discovery
        self.data = {
            CONF_BACKEND: BACKEND_LOOM,
            CONF_INSTANCE_NAME: disc[CONF_INSTANCE_NAME],
            CONF_HOST: disc[CONF_HOST],
            CONF_LOOM_PORT: disc[CONF_LOOM_PORT],
            CONF_TLS: True,
            CONF_VERIFY_TLS: True,
        }
        self._loom_form_error = error_key
        return await self.async_step_loom()

    async def _async_reauth_loom_offer(self) -> LoomLoginOffer:
        """Return the login offer for the daemon of the entry being reauthenticated.

        Probes the stored endpoint. A daemon that does not answer an anonymous
        probe may just be unreachable for it, so the token field and the
        pairing switch are both offered then.
        """
        from openccu_loom_client.exceptions import BaseLoomException  # noqa: PLC0415

        tls, verify_tls = get_tls_settings(data=self.data)
        try:
            return await _async_probe_loom_offer(
                host=self.data[CONF_HOST],
                port=self.data.get(CONF_LOOM_PORT),
                tls=tls,
                verify_tls=verify_tls,
                base_path=DEFAULT_LOOM_BASE_PATH,
            )
        except BaseLoomException as exc:
            _LOGGER.debug("Loom probe of %s failed, offering token and pairing: %s", self.data.get(CONF_HOST), exc)
        return LoomLoginOffer(mode=LoomLoginMode.LEGACY, daemon_token=True, daemon_pairing=True)

    async def _async_run_detection(self) -> None:
        """
        Run backend detection as background task.

        The user name and the password are only sent once the CCU is known to
        offer encrypted connections, or the user agreed to go on without.
        """
        host = self.data[CONF_HOST]
        try:
            validate_host(host=host)
            certificate_trusted = await _async_probe_ccu_tls(host=host)
            if certificate_trusted is None and self._unencrypted_host != host:
                self._needs_unencrypted_consent = True
                return
            # What the form proposes when the detection finds no CCU.
            self.data[CONF_TLS] = certificate_trusted is not None
            self.data[CONF_VERIFY_TLS] = certificate_trusted is True
            self._detection_result = await _async_detect_backend(
                host=host,
                username=self.data[CONF_USERNAME],
                password=self.data[CONF_PASSWORD],
                verify_tls=certificate_trusted is True,
                allow_unencrypted=self._unencrypted_host == host,
            )
        except AuthFailure:
            _LOGGER.warning("Backend detection failed: invalid authentication")
            self._detection_error = "invalid_auth"
            self._detection_error_detail = self.data[CONF_HOST]
            return
        except ValidationException as ve:
            _LOGGER.warning("Backend detection failed: invalid configuration - %s", ve)
            self._detection_error = "invalid_config"
            self._detection_error_detail = str(ve)
            return
        except NoConnectionException as ex:
            _LOGGER.warning("Backend detection failed: connection error - %s", ex)
            self._detection_error = "cannot_connect"
            self._detection_error_detail = str(ex) or self.data[CONF_HOST]
            return
        except BaseHomematicException as ex:
            _LOGGER.warning("Backend detection failed: %s - %s", type(ex).__name__, ex)
            self._detection_error = "cannot_connect"
            self._detection_error_detail = str(ex) or self.data[CONF_HOST]
            return

        if self._detection_result:
            # Enable TLS if detected via connection or if HTTPS redirect is enabled on CCU
            use_tls = self._detection_result.tls or self._detection_result.https_redirect_enabled is True
            _LOGGER.debug(
                "Backend detection successful: backend=%s, interfaces=%s, tls=%s, auth_enabled=%s, https_redirect=%s, use_tls=%s",
                self._detection_result.backend,
                self._detection_result.available_interfaces,
                self._detection_result.tls,
                self._detection_result.auth_enabled,
                self._detection_result.https_redirect_enabled,
                use_tls,
            )
            if not use_tls and self._unencrypted_host != host:
                # The encrypted ports answered, but not as a CCU.
                self._detection_result = None
                self._needs_unencrypted_consent = True
                return
            # Update TLS settings based on detection
            self.data[CONF_TLS] = use_tls
            # Pre-populate interfaces based on detection
            self._apply_detected_interfaces()
        else:
            # No backend found - could be connection, auth, or config issue
            _LOGGER.warning("Backend detection failed: no backend found at host %s", self.data[CONF_HOST])
            self._detection_error = "detection_failed"
            self._detection_error_detail = self.data[CONF_HOST]

    @callback
    def _async_start_detection(self) -> None:
        """Start the backend detection, unless it is running."""
        if self._detection_task:
            return
        self._detection_result = None
        self._detection_error = None
        self._detection_error_detail = None
        self._needs_unencrypted_consent = False
        self._detection_start_time = time.monotonic()
        self._detection_task = self.hass.async_create_task(
            self._async_run_detection(), "homematicip_local_detect_backend"
        )

    async def _async_start_pairing(self, *, kind: str, origin: str, user_input: ConfigType) -> ConfigFlowResult:
        """Record what to pair with and where to return, then enter the pair step."""
        self._pair_kind = kind
        self._pair_origin = origin
        self._pair_pending_input = dict(user_input)
        return await self.async_step_loom_pair()

    async def _async_step_box_pair(self) -> ConfigFlowResult:
        """Pair with the openccu-lite box for a token that opens its gate."""
        from openccu_loom_client import LoomBoxPairingError, PairingFingerprintMismatchError, start_box_pairing  # noqa: PLC0415 - config flow renders without the package
        from openccu_loom_client.exceptions import BaseLoomException  # noqa: PLC0415

        if self._pair_task is None:
            conn = self._pair_connection()
            integration = await async_get_integration(self.hass, DOMAIN)
            try:
                # The box's own web server: its port follows the TLS flag
                # (443/80), as for the connection through the box itself.
                self._pair_session = await start_box_pairing(
                    host=conn["host"],
                    tls=conn["tls"],
                    verify_tls=conn["verify_tls"],
                    app="homematicip_local",
                    app_version=str(integration.version or ""),
                    instance=self.hass.config.location_name or "",
                )
            except LoomBoxPairingError as exc:
                return await self._pair_return_to_origin(error_key=_box_pairing_error_key(code=exc.code))
            except PairingFingerprintMismatchError:
                return await self._pair_return_to_origin(error_key="pairing_mismatch")
            except BaseLoomException:
                return await self._pair_return_to_origin(error_key="cannot_connect")
            self._pair_task = self.hass.async_create_task(self._pair_session.wait())

        if not self._pair_task.done():
            return self.async_show_progress(
                step_id="loom_pair",
                progress_action="loom_box_pairing",
                progress_task=self._pair_task,
                description_placeholders={
                    "code": self._pair_session.code,
                    CONF_HOST: self._pair_connection()["host"],
                },
            )
        return self.async_show_progress_done(next_step_id="loom_pair_done")

    @callback
    def _async_too_many_discoveries(self, *, source: str) -> bool:
        """Return whether as many discovered systems of the source wait for the user as are shown at most."""
        return (
            len(self._async_in_progress(include_uninitialized=True, match_context={"source": source}))
            >= MAX_DISCOVERY_FLOWS
        )

    @callback
    def _async_update_entry_and_reload(self, *, entry: ConfigEntry, data: ConfigType) -> None:
        """Update the entry and trigger exactly one reload.

        Replaces :meth:`ConfigFlow.async_update_reload_and_abort` for this
        integration: a loaded entry already reloads through the registered
        update listener when its data changes, so scheduling a reload as
        well would reload twice (deprecated with HA 2026.12). Only unloaded
        entries and unchanged data need the explicit reload.
        """
        changed = self.hass.config_entries.async_update_entry(entry, data=data)
        if not (changed and entry.state is ConfigEntryState.LOADED):
            self.hass.config_entries.async_schedule_reload(entry.entry_id)

    @callback
    def _async_update_reload_and_abort_entry(
        self, *, entry: ConfigEntry, data: ConfigType, reason: str
    ) -> ConfigFlowResult:
        """Update the entry, trigger exactly one reload and abort the flow."""
        self._async_update_entry_and_reload(entry=entry, data=data)
        return self.async_abort(reason=reason)

    def _get_undetected_interfaces(self) -> list[Interface]:
        """Return list of enabled interfaces that were not detected on the CCU."""
        if not self._detection_result:
            return []

        detected = set(self._detection_result.available_interfaces)
        configured = set(self.data.get(CONF_INTERFACE, {}).keys())

        return sorted(configured - detected, key=lambda i: i.value)

    def _pair_connection(self) -> dict[str, Any]:
        """Return host/port/tls knobs for the pairing ask, per origin."""
        src = self._loom_discovery if self._pair_origin == "loom_token" else self.data
        return {
            "host": src[CONF_HOST],
            "port": src.get(CONF_LOOM_PORT),
            "tls": src.get(CONF_TLS, True),
            "verify_tls": src.get(CONF_VERIFY_TLS, True),
            "base_path": src.get(CONF_LOOM_BASE_PATH),
        }

    async def _pair_return_to_origin(self, *, error_key: str | None = None) -> ConfigFlowResult:
        """Drop pairing state and re-render the step the pairing came from."""
        self._pair_session = None
        self._pair_task = None
        self._pair_error_key = error_key
        if self._pair_origin == "reauth":
            return await self.async_step_reauth_loom_box()
        if self._pair_origin == "reauth_loom":
            return await self.async_step_reauth_loom()
        # Re-render the form the pairing came from — never the browse or the
        # connection step: the user already sat on that form, and a fresh
        # mDNS pick would both swallow the error and throw them back to the
        # daemon list.
        if self._pair_origin == "loom_token":
            return await self.async_step_loom_token()
        return await self.async_step_loom_credentials()

    async def _validate_and_finish_config_flow(self) -> ConfigFlowResult:
        """Validate and finish the config flow.

        A serial already configured on the loom backend is switched to the
        direct-CCU backend in place after the user confirmed it: the existing
        entry keeps its entry_id, instance name and advanced config (incl.
        sub_devices_enabled), so entities and history survive the switch.
        """

        errors = {}
        description_placeholders = _get_step_placeholders(STEP_CENTRAL, TOTAL_STEPS_BASIC)

        try:
            system_information = await _async_validate_config_and_get_system_information(
                hass=self.hass, data=self.data, entry_id="validate"
            )
            if system_information is not None:
                serial = system_information.serial
                await self.async_set_unique_id(serial)
                existing_entry = self._async_configured_entry(serial=serial)
                if existing_entry is not None:
                    if existing_entry.data.get(CONF_BACKEND, BACKEND_CCU) != BACKEND_LOOM:
                        return self.async_abort(
                            reason="already_configured",
                            description_placeholders={"serial": serial or "unknown"},
                        )
                    # The entry of the other backend is switched in place, once the user agrees.
                    self._backend_switch = {"entry_id": existing_entry.entry_id, "data": dict(self.data)}
                    return await self.async_step_backend_switch()
            if is_instance_name_used(hass=self.hass, instance_name=self.data[CONF_INSTANCE_NAME]):
                raise InstanceNameInUse
        except AuthFailure:
            errors["base"] = "invalid_auth"
            description_placeholders["invalid_items"] = self.data[CONF_HOST]
        except InstanceNameInUse:
            errors[CONF_INSTANCE_NAME] = "instance_name_in_use"
        except InvalidConfig as ic:
            errors["base"] = "invalid_config"
            description_placeholders["invalid_items"] = ic.args[0]
        except BaseHomematicException as bhe:
            errors["base"] = "cannot_connect"
            description_placeholders["invalid_items"] = bhe.args[0]
        else:
            return self.async_create_entry(title=self.data[CONF_INSTANCE_NAME], data=self.data)

        return self.async_show_form(
            step_id="central",
            data_schema=get_domain_schema(data=self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )


class HomematicIPLocalOptionsFlowHandler(_PlainPlaceholdersMixin, OptionsFlow):
    """Handle Homematic(IP) Local for OpenCCU options."""

    def __init__(self, entry: ConfigEntry) -> None:
        """Initialize Homematic(IP) Local for OpenCCU options flow."""
        self.entry = entry
        # An entry whose setup failed has none, and its options are how the user repairs it.
        self._control_unit: ControlUnit | None = getattr(entry, "runtime_data", None)
        self.data: ConfigType = deepcopy(dict(self.entry.data))
        self._validation_error: str | None = None
        # The CCUs of a daemon that does not serve the entry's, and the serial of
        # another system the connection reached; set while the user is asked.
        self._other_ccus: str = ""
        self._move_serial: str | None = None

    @property
    def _is_loom(self) -> bool:
        """Return whether this entry uses the openccu-loom backend."""
        return self.entry.data.get(CONF_BACKEND) == BACKEND_LOOM

    async def async_step_advanced_settings(self, advanced_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle advanced settings (MQTT, device options, etc.)."""
        if self._is_loom:
            if advanced_input is not None:
                _update_loom_advanced_settings_input(data=self.data, advanced_input=advanced_input)
                self.hass.config_entries.async_update_entry(entry=self.entry, data=self.data)
                return self.async_create_entry(title="", data=dict(self.entry.options))
            return self.async_show_form(
                step_id="advanced_settings",
                data_schema=get_loom_advanced_settings_schema(data=self.data),
            )

        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {}

        if advanced_input is not None:
            _update_advanced_settings_input(data=self.data, advanced_input=advanced_input)
            try:
                if (
                    rival := async_get_mqtt_prefix_rival(hass=self.hass, entry_id=self.entry.entry_id, data=self.data)
                ) is not None:
                    raise MqttPrefixInUse(rival.title)
                system_information = await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id=self.entry.entry_id
                )
                return await self._async_finish_ccu_options(system_information=system_information)
            except MqttPrefixInUse as err:
                errors[CONF_MQTT_PREFIX] = "mqtt_prefix_in_use"
                description_placeholders["other"] = str(err)
            except AuthFailure:
                errors["base"] = "invalid_auth"
                description_placeholders["invalid_items"] = self.data[CONF_HOST]
            except InvalidConfig as ic:
                errors["base"] = "invalid_config"
                description_placeholders["invalid_items"] = ic.args[0]
            except BaseHomematicException as bhe:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = bhe.args[0]

        return self.async_show_form(
            step_id="advanced_settings",
            data_schema=get_advanced_settings_schema(
                data=self.data,
                all_un_ignore_parameters=self._control_unit.central.query_facade.get_un_ignore_candidates(
                    include_master=True
                )
                if self._control_unit is not None
                else [],
            ),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_connection(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle connection settings (host, credentials)."""
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {}

        if user_input is not None:
            self.data = _get_ccu_data(self.data, user_input=user_input)
            try:
                system_information = await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id=self.entry.entry_id
                )
                return await self._async_finish_ccu_options(system_information=system_information)
            except AuthFailure:
                errors["base"] = "invalid_auth"
                description_placeholders["invalid_items"] = self.data[CONF_HOST]
            except InvalidConfig as ic:
                errors["base"] = "invalid_config"
                description_placeholders["invalid_items"] = ic.args[0]
            except BaseHomematicException as bhe:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = bhe.args[0]

        return self.async_show_form(
            step_id="connection",
            data_schema=get_options_schema(data=self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_init(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Show menu for options configuration."""
        if self._is_loom:
            # The daemon owns interfaces and program/sysvar scanning, so those
            # steps are omitted; the connection step targets the daemon.
            return self.async_show_menu(
                step_id="init",
                menu_options=["loom_connection", "advanced_settings", "permissions"],
            )
        return self.async_show_menu(
            step_id="init",
            menu_options=["connection", "interfaces", "programs_sysvars", "advanced_settings", "permissions"],
        )

    async def async_step_interfaces(self, interface_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle interface configuration (TLS + interface checkboxes, same as Config Flow)."""
        if interface_input is not None and CONF_ENABLE_HMIP_RF in interface_input:
            # Use simplified update function (automatic ports based on TLS)
            _update_tls_interfaces_input(data=self.data, interface_input=interface_input)

            # Check if user wants to configure custom ports
            if interface_input.get(CONF_CUSTOM_PORT_CONFIG, False):
                _LOGGER.debug("Options Flow: User requested custom port configuration")
                return await self.async_step_interfaces_port_config()

            # User didn't request custom ports - validate with defaults
            try:
                system_information = await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id=self.entry.entry_id
                )
                return await self._async_finish_ccu_options(system_information=system_information)
            except AuthFailure:
                # Auth errors should go back to connection step
                _LOGGER.debug("Options Flow: Authentication failed")
                return self.async_show_form(
                    step_id="interfaces",
                    data_schema=get_tls_interfaces_schema(data=self.data),
                    errors={"base": "invalid_auth"},
                    description_placeholders={"invalid_items": self.data[CONF_HOST]},
                )
            except (NoConnectionException, InvalidConfig, BaseHomematicException) as ex:
                # Connection/config errors - show port configuration
                _LOGGER.debug("Options Flow: Validation failed with default ports, showing port config: %s", ex)
                self._validation_error = str(ex) or self.data.get(CONF_HOST, "")
                return await self.async_step_interfaces_port_config()

        return self.async_show_form(
            step_id="interfaces",
            data_schema=get_tls_interfaces_schema(data=self.data),
        )

    async def async_step_interfaces_port_config(self, port_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle port configuration for Options Flow (shown on request or validation error)."""
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {
            "invalid_items": "",
            "error_detail": "",
            "retry_hint": "",
        }

        if port_input is not None:
            _update_port_config_input(data=self.data, port_input=port_input)

            # Validate configuration with updated ports
            try:
                system_information = await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id=self.entry.entry_id
                )
                return await self._async_finish_ccu_options(system_information=system_information)
            except AuthFailure:
                errors["base"] = "invalid_auth"
                description_placeholders["invalid_items"] = self.data[CONF_HOST]
            except InvalidConfig as ic:
                errors["base"] = "invalid_config"
                description_placeholders["invalid_items"] = str(ic)
            except NoConnectionException as exc:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = str(exc) or self.data.get(CONF_HOST, "")
            except BaseHomematicException as bhe:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = bhe.args[0] if bhe.args else self.data.get(CONF_HOST, "")

        # Show validation error from interfaces step if present
        if not errors and hasattr(self, "_validation_error") and self._validation_error:
            errors["base"] = "cannot_connect"
            description_placeholders["invalid_items"] = self._validation_error
            description_placeholders["error_detail"] = (
                "Default ports did not work. Please adjust the port configuration below."
            )
            description_placeholders["retry_hint"] = (
                "Check if your CCU uses non-standard ports or if a firewall blocks the connection."
            )
            self._validation_error = None

        # Add TLS status info to placeholders
        tls_enabled = self.data.get(CONF_TLS, False)
        description_placeholders["tls_status"] = "enabled" if tls_enabled else "disabled"

        return self.async_show_form(
            step_id="interfaces_port_config",
            data_schema=get_port_config_schema(data=self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_loom_connection(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle openccu-loom daemon connection settings (host, port, TLS, the entry's credential).

        A box entry edits its box token, any other entry its daemon token;
        moving an entry between the two is not done here. An emptied box
        token keeps the stored box credential.
        """
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {"invalid_items": ""}

        if user_input is not None:
            self.data = _merge_loom_connection_input(data=self.data, user_input=user_input)
            check = await _async_check_loom_connection(hass=self.hass, entry=self.entry, data=self.data)
            if check.other_ccus is not None:
                self._other_ccus = check.other_ccus
                return await self.async_step_loom_other_ccu()
            if check.failure is None:
                self.hass.config_entries.async_update_entry(entry=self.entry, data=self.data)
                return self.async_create_entry(title="", data=dict(self.entry.options))
            errors["base"], description_placeholders["invalid_items"] = check.failure

        return self.async_show_form(
            step_id="loom_connection",
            data_schema=get_loom_options_schema(data=self.data),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def async_step_loom_other_ccu(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Confirm connecting the entry to a daemon that does not serve its CCU."""
        if user_input is None:
            return self.async_show_form(
                step_id="loom_other_ccu",
                data_schema=vol.Schema({}),
                description_placeholders=_other_ccu_placeholders(entry=self.entry, ccus=self._other_ccus),
            )
        self.hass.config_entries.async_update_entry(entry=self.entry, data=self.data)
        return self.async_create_entry(title="", data=dict(self.entry.options))

    async def async_step_move(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Confirm moving the entry onto a system with another serial (new hardware)."""
        if user_input is None or self._move_serial is None:
            return self.async_show_form(
                step_id="move",
                data_schema=vol.Schema({}),
                description_placeholders={
                    CONF_NAME: self.entry.title,
                    "old_serial": self.entry.unique_id or "",
                    "new_serial": self._move_serial or "",
                },
            )
        await _async_move_ccu_entry(hass=self.hass, entry=self.entry, new_serial=self._move_serial, data=self.data)
        return self.async_create_entry(title="", data=dict(self.entry.options))

    async def async_step_permissions(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle non-admin permission settings."""
        if user_input is not None:
            if user_input.get(CONF_NON_ADMIN_PERMISSIONS, False):
                permissions: list[str] = ["schedule_edit"]
            else:
                permissions = []
            new_options = dict(self.entry.options)
            new_options[CONF_NON_ADMIN_PERMISSIONS] = permissions
            self.hass.config_entries.async_update_entry(entry=self.entry, options=new_options)
            return self.async_create_entry(title="", data=new_options)

        current_enabled = "schedule_edit" in self.entry.options.get(CONF_NON_ADMIN_PERMISSIONS, [])
        return self.async_show_form(
            step_id="permissions",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_NON_ADMIN_PERMISSIONS,
                        default=current_enabled,
                    ): BOOLEAN_SELECTOR,
                }
            ),
        )

    async def async_step_programs_sysvars(self, user_input: ConfigType | None = None) -> ConfigFlowResult:
        """Handle programs and system variables configuration."""
        errors: dict[str, str] = {}
        description_placeholders: dict[str, str] = {}

        if user_input is not None:
            # Update only program/sysvar related settings
            advanced_config = self.data.get(CONF_ADVANCED_CONFIG, {})
            advanced_config[CONF_ENABLE_PROGRAM_SCAN] = user_input.get(
                CONF_ENABLE_PROGRAM_SCAN, DEFAULT_ENABLE_PROGRAM_SCAN
            )
            advanced_config[CONF_PROGRAM_MARKERS] = user_input.get(CONF_PROGRAM_MARKERS, DEFAULT_PROGRAM_MARKERS)
            advanced_config[CONF_ENABLE_SYSVAR_SCAN] = user_input.get(
                CONF_ENABLE_SYSVAR_SCAN, DEFAULT_ENABLE_SYSVAR_SCAN
            )
            advanced_config[CONF_SYSVAR_MARKERS] = user_input.get(CONF_SYSVAR_MARKERS, DEFAULT_SYSVAR_MARKERS)
            advanced_config[CONF_SYS_SCAN_INTERVAL] = user_input.get(CONF_SYS_SCAN_INTERVAL, DEFAULT_SYS_SCAN_INTERVAL)
            self.data[CONF_ADVANCED_CONFIG] = advanced_config
            try:
                system_information = await _async_validate_config_and_get_system_information(
                    hass=self.hass, data=self.data, entry_id=self.entry.entry_id
                )
                return await self._async_finish_ccu_options(system_information=system_information)
            except AuthFailure:
                errors["base"] = "invalid_auth"
                description_placeholders["invalid_items"] = self.data[CONF_HOST]
            except InvalidConfig as ic:
                errors["base"] = "invalid_config"
                description_placeholders["invalid_items"] = ic.args[0]
            except BaseHomematicException as bhe:
                errors["base"] = "cannot_connect"
                description_placeholders["invalid_items"] = bhe.args[0]

        advanced_config = self.data.get(CONF_ADVANCED_CONFIG, {})
        return self.async_show_form(
            step_id="programs_sysvars",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_ENABLE_PROGRAM_SCAN,
                        default=advanced_config.get(CONF_ENABLE_PROGRAM_SCAN, DEFAULT_ENABLE_PROGRAM_SCAN),
                    ): BOOLEAN_SELECTOR,
                    vol.Optional(
                        CONF_PROGRAM_MARKERS,
                        default=advanced_config.get(CONF_PROGRAM_MARKERS, DEFAULT_PROGRAM_MARKERS),
                    ): SelectSelector(
                        config=SelectSelectorConfig(
                            mode=SelectSelectorMode.DROPDOWN,
                            multiple=True,
                            sort=True,
                            options=[str(v) for v in DescriptionMarker if v != DescriptionMarker.HAHM],
                        )
                    ),
                    vol.Required(
                        CONF_ENABLE_SYSVAR_SCAN,
                        default=advanced_config.get(CONF_ENABLE_SYSVAR_SCAN, DEFAULT_ENABLE_SYSVAR_SCAN),
                    ): BOOLEAN_SELECTOR,
                    vol.Optional(
                        CONF_SYSVAR_MARKERS,
                        default=advanced_config.get(CONF_SYSVAR_MARKERS, DEFAULT_SYSVAR_MARKERS),
                    ): SelectSelector(
                        config=SelectSelectorConfig(
                            mode=SelectSelectorMode.DROPDOWN,
                            multiple=True,
                            sort=True,
                            options=[str(v) for v in DescriptionMarker],
                        )
                    ),
                    vol.Required(
                        CONF_SYS_SCAN_INTERVAL,
                        default=advanced_config.get(CONF_SYS_SCAN_INTERVAL, DEFAULT_SYS_SCAN_INTERVAL),
                    ): SCAN_INTERVAL_SELECTOR,
                }
            ),
            errors=errors,
            description_placeholders=description_placeholders,
        )

    async def _async_finish_ccu_options(self, *, system_information: SystemInformation | None) -> ConfigFlowResult:
        """Save validated CCU options, or ask first when the connection reached another system."""
        if (new_serial := _other_serial(entry=self.entry, system_information=system_information)) is None:
            unique_id = self.entry.unique_id
            if (
                unique_id is None
                and (serial := _identifying_serial(system_information=system_information))
                and not _async_is_serial_taken(hass=self.hass, entry=self.entry, serial=serial)
            ):
                unique_id = serial
            self.hass.config_entries.async_update_entry(entry=self.entry, unique_id=unique_id, data=self.data)
            return self.async_create_entry(title="", data=dict(self.entry.options))
        if _async_is_serial_taken(hass=self.hass, entry=self.entry, serial=new_serial):
            return self.async_abort(reason="already_configured", description_placeholders={"serial": new_serial})
        self._move_serial = new_serial
        return await self.async_step_move()


def _get_loom_data(data: ConfigType, user_input: ConfigType) -> ConfigType:
    """Merge openccu-loom daemon connection input into the existing entry data."""
    loom_data = dict(data)
    loom_data[CONF_HOST] = user_input[CONF_HOST]
    loom_data[CONF_TLS] = user_input.get(CONF_TLS, True)
    loom_data[CONF_VERIFY_TLS] = user_input.get(CONF_VERIFY_TLS, True)
    if (port := user_input.get(CONF_LOOM_PORT)) is not None:
        loom_data[CONF_LOOM_PORT] = int(port)
    elif CONF_LOOM_PORT in loom_data:
        del loom_data[CONF_LOOM_PORT]
    if token := user_input.get(CONF_LOOM_TOKEN):
        loom_data[CONF_LOOM_TOKEN] = token
    # A cleared box token switches back to the direct daemon connection; a
    # box web account from an earlier release goes either way.
    for box_key in (CONF_LOOM_BOX_TOKEN, *LEGACY_LOOM_BOX_KEYS):
        loom_data.pop(box_key, None)
    if box_token := user_input.get(CONF_LOOM_BOX_TOKEN):
        loom_data[CONF_LOOM_BOX_TOKEN] = box_token
    return loom_data


def _merge_loom_connection_input(*, data: ConfigType, user_input: ConfigType) -> ConfigType:
    """Return a loom entry's data with a connection form's input merged in.

    The form shows the entry's own credential (see
    :func:`get_loom_options_schema`). A credential field left empty keeps the
    credential the entry holds, including a box web account from an earlier
    release.
    """
    stored_box = (
        {key: data[key] for key in (CONF_LOOM_BOX_TOKEN, *LEGACY_LOOM_BOX_KEYS) if data.get(key)}
        if _is_loom_box_entry(data=data)
        else {}
    )
    merged = _get_loom_data(data, user_input=user_input)
    if not user_input.get(CONF_LOOM_BOX_TOKEN):
        merged.update(stored_box)
    return merged


async def _async_check_loom_connection(
    *, hass: HomeAssistant, entry: ConfigEntry, data: ConfigType
) -> LoomConnectionCheck:
    """Check changed data of a loom entry against its daemon.

    The client's ``check_config`` validates the data only, so the daemon is
    asked for its CCUs with the connection the running entry will use
    (``ControlConfig._create_loom_central``: no base path). The error keys are
    the ones the loom setup's credentials step maps the same failures to.
    """
    host = str(data.get(CONF_HOST, ""))
    tls, verify_tls = get_tls_settings(data=data)
    try:
        await ControlConfig(hass=hass, entry_id=entry.entry_id, data=data).check_config()
        ccus = await _async_loom_list_ccus(
            hass,
            host=host,
            port=data.get(CONF_LOOM_PORT),
            tls=tls,
            verify_tls=verify_tls,
            token=data.get(CONF_LOOM_TOKEN),
            base_path=None,
            box=data,
        )
    except AuthFailure:
        return LoomConnectionCheck(failure=("invalid_auth", host))
    except InvalidConfig as exc:
        return LoomConnectionCheck(failure=("invalid_config", str((exc.args[0] if exc.args else "") or host)))
    except _loom_incompatible_version_error():
        # Must precede BaseHomematicException, which it subclasses.
        return LoomConnectionCheck(failure=("incompatible_version", host))
    except BaseHomematicException as exc:
        return LoomConnectionCheck(failure=("cannot_connect", str((exc.args[0] if exc.args else "") or host)))
    return LoomConnectionCheck(other_ccus=_other_ccus(ccus=ccus, serial=entry.unique_id))


def _is_loom_box_entry(*, data: ConfigType) -> bool:
    """Return whether a loom entry reaches the daemon through an openccu-lite box.

    True for a box token, and for the box web account an earlier release
    stored instead of one.
    """
    if data.get(CONF_BACKEND) != BACKEND_LOOM:
        return False
    return bool(data.get(CONF_LOOM_BOX_TOKEN)) or any(data.get(key) for key in LEGACY_LOOM_BOX_KEYS)


def _box_pairing_error_key(*, code: str) -> str:
    """Return the form error key for an openccu-lite box's pairing refusal code."""
    return {
        "pairing-off": "loom_box_pairing_off",
        "not-local": "loom_box_pairing_not_local",
        "invalid": "loom_box_pairing_invalid",
    }.get(code, "loom_box_pairing_refused")


def _update_loom_advanced_settings_input(data: ConfigType, advanced_input: ConfigType) -> None:
    """Update data with the loom backend's HA-side advanced settings only.

    The daemon owns CCU-behaviour parity, so only the HA-side toggles are
    written; existing advanced-config keys are preserved untouched.
    """
    if not advanced_input:
        return
    advanced_config = dict(data.get(CONF_ADVANCED_CONFIG, {}))
    advanced_config[CONF_ENABLE_SYSTEM_NOTIFICATIONS] = advanced_input[CONF_ENABLE_SYSTEM_NOTIFICATIONS]
    advanced_config[CONF_ENABLE_SUB_DEVICES] = advanced_input.get(CONF_ENABLE_SUB_DEVICES, DEFAULT_ENABLE_SUB_DEVICES)
    advanced_config[CONF_DISABLE_CONFIG_PANEL] = advanced_input.get(
        CONF_DISABLE_CONFIG_PANEL, DEFAULT_DISABLE_CONFIG_PANEL
    )
    data[CONF_ADVANCED_CONFIG] = advanced_config


def _get_ccu_data(data: ConfigType, user_input: ConfigType) -> ConfigType:
    """Get CCU data from user input. TLS and ports are set from interface step or detection."""
    ccu_data = {
        CONF_BACKEND: BACKEND_CCU,
        CONF_INSTANCE_NAME: user_input.get(CONF_INSTANCE_NAME, data.get(CONF_INSTANCE_NAME)),
        CONF_HOST: user_input[CONF_HOST],
        CONF_USERNAME: user_input[CONF_USERNAME],
        CONF_PASSWORD: user_input.get(CONF_PASSWORD) or data.get(CONF_PASSWORD, ""),
        # TLS and JSON port preserved from data (set by detection or interface step)
        CONF_TLS: data.get(CONF_TLS, DEFAULT_TLS),
        CONF_VERIFY_TLS: data.get(CONF_VERIFY_TLS, False),
        CONF_INTERFACE: data.get(CONF_INTERFACE, {}),
        CONF_ADVANCED_CONFIG: data.get(CONF_ADVANCED_CONFIG, {}),
    }
    # Callback settings: prefer user_input (Options Flow), fall back to data (Config Flow Advanced step)
    if ((callback_host := user_input.get(CONF_CALLBACK_HOST)) and callback_host.strip() != "") or (
        (callback_host := data.get(CONF_CALLBACK_HOST)) and callback_host.strip() != ""
    ):
        ccu_data[CONF_CALLBACK_HOST] = callback_host
    if (callback_port_xml_rpc := user_input.get(CONF_CALLBACK_PORT_XML_RPC)) is not None or (
        callback_port_xml_rpc := data.get(CONF_CALLBACK_PORT_XML_RPC)
    ) is not None:
        ccu_data[CONF_CALLBACK_PORT_XML_RPC] = callback_port_xml_rpc
    # JSON port is preserved from data (set by interface step)
    if (json_port := data.get(CONF_JSON_PORT)) is not None:
        ccu_data[CONF_JSON_PORT] = json_port

    return ccu_data


def _update_interface_input(data: ConfigType, interface_input: ConfigType) -> None:
    """Update data with interface input including TLS settings and JSON port."""
    if not interface_input:
        return

    # Update TLS settings from interface input
    data[CONF_TLS] = interface_input[CONF_TLS]
    data[CONF_VERIFY_TLS] = interface_input[CONF_VERIFY_TLS]

    # Update JSON port from interface input
    if (json_port := interface_input.get(CONF_JSON_PORT)) is not None:
        data[CONF_JSON_PORT] = json_port
    elif CONF_JSON_PORT in data:
        del data[CONF_JSON_PORT]

    # Update interface configuration
    data[CONF_INTERFACE] = {}
    if interface_input[CONF_ENABLE_HMIP_RF] is True:
        data[CONF_INTERFACE][Interface.HMIP_RF] = {
            CONF_PORT: interface_input[CONF_HMIP_RF_PORT],
        }
    if interface_input[CONF_ENABLE_BIDCOS_RF] is True:
        data[CONF_INTERFACE][Interface.BIDCOS_RF] = {
            CONF_PORT: interface_input[CONF_BIDCOS_RF_PORT],
        }
    if interface_input[CONF_ENABLE_VIRTUAL_DEVICES] is True:
        data[CONF_INTERFACE][Interface.VIRTUAL_DEVICES] = {
            CONF_PORT: interface_input[CONF_VIRTUAL_DEVICES_PORT],
            CONF_PATH: interface_input.get(CONF_VIRTUAL_DEVICES_PATH),
        }
    if interface_input[CONF_ENABLE_BIDCOS_WIRED] is True:
        data[CONF_INTERFACE][Interface.BIDCOS_WIRED] = {
            CONF_PORT: interface_input[CONF_BIDCOS_WIRED_PORT],
        }
    if interface_input[CONF_ENABLE_CCU_JACK] is True:
        data[CONF_INTERFACE][Interface.CCU_JACK] = {}
    if interface_input[CONF_ENABLE_CUXD] is True:
        data[CONF_INTERFACE][Interface.CUXD] = {}


def _update_tls_interfaces_input(data: ConfigType, interface_input: ConfigType) -> None:
    """Update data with TLS + interface selection using default ports (for simplified flow)."""
    if not interface_input:
        return

    # Update TLS settings from interface input
    tls = interface_input[CONF_TLS]
    data[CONF_TLS] = tls
    data[CONF_VERIFY_TLS] = interface_input[CONF_VERIFY_TLS]

    # Get custom ports (if any)
    custom_ports: dict[str, int] = data.get(CONF_CUSTOM_PORTS, {})

    # Update interface configuration with default ports (or custom if set)
    data[CONF_INTERFACE] = {}

    def _get_port(interface: Interface) -> int:
        """Get custom port if available, otherwise TLS-based default."""
        if interface.value in custom_ports:
            return int(custom_ports[interface.value])
        return int(get_interface_default_port(interface=interface, tls=tls) or 0)

    if interface_input[CONF_ENABLE_HMIP_RF] is True:
        data[CONF_INTERFACE][Interface.HMIP_RF] = {CONF_PORT: _get_port(Interface.HMIP_RF)}
    if interface_input[CONF_ENABLE_BIDCOS_RF] is True:
        data[CONF_INTERFACE][Interface.BIDCOS_RF] = {CONF_PORT: _get_port(Interface.BIDCOS_RF)}
    if interface_input[CONF_ENABLE_VIRTUAL_DEVICES] is True:
        data[CONF_INTERFACE][Interface.VIRTUAL_DEVICES] = {
            CONF_PORT: _get_port(Interface.VIRTUAL_DEVICES),
            CONF_PATH: IF_VIRTUAL_DEVICES_PATH,
        }
    if interface_input[CONF_ENABLE_BIDCOS_WIRED] is True:
        data[CONF_INTERFACE][Interface.BIDCOS_WIRED] = {CONF_PORT: _get_port(Interface.BIDCOS_WIRED)}
    if interface_input[CONF_ENABLE_CCU_JACK] is True:
        data[CONF_INTERFACE][Interface.CCU_JACK] = {}
    if interface_input[CONF_ENABLE_CUXD] is True:
        data[CONF_INTERFACE][Interface.CUXD] = {}


def _update_port_config_input(data: ConfigType, port_input: ConfigType) -> None:
    """
    Update data with port configuration input (for custom port configuration).

    Note: Callback settings have been moved to advanced configuration.
    """
    if not port_input:
        return

    tls = data.get(CONF_TLS, False)
    interfaces = data.get(CONF_INTERFACE, {})

    # Track custom ports (non-default)
    custom_ports: dict[str, int] = data.get(CONF_CUSTOM_PORTS, {})

    # Update JSON port
    if (json_port := port_input.get(CONF_JSON_PORT)) and json_port != get_json_rpc_default_port(tls=tls):
        data[CONF_JSON_PORT] = json_port
    elif CONF_JSON_PORT in data:
        del data[CONF_JSON_PORT]

    # Update interface ports
    for interface in (Interface.HMIP_RF, Interface.BIDCOS_RF, Interface.VIRTUAL_DEVICES, Interface.BIDCOS_WIRED):
        if interface not in interfaces:
            continue

        port_key = {
            Interface.HMIP_RF: CONF_HMIP_RF_PORT,
            Interface.BIDCOS_RF: CONF_BIDCOS_RF_PORT,
            Interface.VIRTUAL_DEVICES: CONF_VIRTUAL_DEVICES_PORT,
            Interface.BIDCOS_WIRED: CONF_BIDCOS_WIRED_PORT,
        }[interface]

        if port_key in port_input:
            port = port_input[port_key]
            interfaces[interface][CONF_PORT] = port
            # Track if it's a custom (non-default) port
            if not is_interface_default_port(interface=interface, port=port):
                custom_ports[interface.value] = port
            elif interface.value in custom_ports:
                del custom_ports[interface.value]

    # Update VirtualDevices path if present
    if Interface.VIRTUAL_DEVICES in interfaces and CONF_VIRTUAL_DEVICES_PATH in port_input:
        interfaces[Interface.VIRTUAL_DEVICES][CONF_PATH] = port_input[CONF_VIRTUAL_DEVICES_PATH]

    # Store custom ports only if non-empty
    if custom_ports:
        data[CONF_CUSTOM_PORTS] = custom_ports
    elif CONF_CUSTOM_PORTS in data:
        del data[CONF_CUSTOM_PORTS]


def _update_advanced_input(data: ConfigType, advanced_input: ConfigType) -> None:
    """Update data with advanced input (for advanced step with all fields including callbacks)."""
    if not advanced_input:
        return

    # Update callback settings (moved here from port config)
    if callback_host := advanced_input.get(CONF_CALLBACK_HOST):
        data[CONF_CALLBACK_HOST] = callback_host
    elif CONF_CALLBACK_HOST in data:
        del data[CONF_CALLBACK_HOST]

    if callback_port := advanced_input.get(CONF_CALLBACK_PORT_XML_RPC):
        data[CONF_CALLBACK_PORT_XML_RPC] = callback_port
    elif CONF_CALLBACK_PORT_XML_RPC in data:
        del data[CONF_CALLBACK_PORT_XML_RPC]

    # Update advanced config settings
    data[CONF_ADVANCED_CONFIG] = {}
    data[CONF_ADVANCED_CONFIG][CONF_LISTEN_ON_ALL_IP] = advanced_input[CONF_LISTEN_ON_ALL_IP]
    data[CONF_ADVANCED_CONFIG][CONF_PROGRAM_MARKERS] = advanced_input[CONF_PROGRAM_MARKERS]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_PROGRAM_SCAN] = advanced_input[CONF_ENABLE_PROGRAM_SCAN]
    data[CONF_ADVANCED_CONFIG][CONF_SYSVAR_MARKERS] = advanced_input[CONF_SYSVAR_MARKERS]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_SYSVAR_SCAN] = advanced_input[CONF_ENABLE_SYSVAR_SCAN]
    data[CONF_ADVANCED_CONFIG][CONF_SYS_SCAN_INTERVAL] = advanced_input[CONF_SYS_SCAN_INTERVAL]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_SYSTEM_NOTIFICATIONS] = advanced_input[CONF_ENABLE_SYSTEM_NOTIFICATIONS]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_MQTT] = advanced_input[CONF_ENABLE_MQTT]
    data[CONF_ADVANCED_CONFIG][CONF_MQTT_PREFIX] = advanced_input[CONF_MQTT_PREFIX]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_SUB_DEVICES] = advanced_input[CONF_ENABLE_SUB_DEVICES]
    data[CONF_ADVANCED_CONFIG][CONF_DISABLE_CONFIG_PANEL] = advanced_input[CONF_DISABLE_CONFIG_PANEL]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_LIGHT_LAST_BRIGHTNESS] = advanced_input[CONF_ENABLE_LIGHT_LAST_BRIGHTNESS]
    data[CONF_ADVANCED_CONFIG][CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE] = advanced_input[
        CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE
    ]
    data[CONF_ADVANCED_CONFIG][CONF_OPTIONAL_SETTINGS] = advanced_input[CONF_OPTIONAL_SETTINGS]
    data[CONF_ADVANCED_CONFIG][CONF_COMMAND_RETRY_MAX_ATTEMPTS] = advanced_input.get(
        CONF_COMMAND_RETRY_MAX_ATTEMPTS, DEFAULT_COMMAND_RETRY_MAX_ATTEMPTS
    )
    data[CONF_ADVANCED_CONFIG][CONF_COMMAND_THROTTLE_INTERVAL] = advanced_input[CONF_COMMAND_THROTTLE_INTERVAL]

    if advanced_input.get(CONF_UN_IGNORES):
        data[CONF_ADVANCED_CONFIG][CONF_UN_IGNORES] = advanced_input[CONF_UN_IGNORES]


def _update_advanced_settings_input(data: ConfigType, advanced_input: ConfigType) -> None:
    """Update data with advanced settings input (preserves program/sysvar settings)."""
    if not advanced_input:
        return

    # Update callback settings (moved here from connection step)
    if callback_host := advanced_input.get(CONF_CALLBACK_HOST):
        data[CONF_CALLBACK_HOST] = callback_host
    elif CONF_CALLBACK_HOST in data:
        del data[CONF_CALLBACK_HOST]

    if callback_port := advanced_input.get(CONF_CALLBACK_PORT_XML_RPC):
        data[CONF_CALLBACK_PORT_XML_RPC] = callback_port
    elif CONF_CALLBACK_PORT_XML_RPC in data:
        del data[CONF_CALLBACK_PORT_XML_RPC]

    # Preserve existing program/sysvar settings (configured separately in programs_sysvars step)
    existing_config = data.get(CONF_ADVANCED_CONFIG, {})
    data[CONF_ADVANCED_CONFIG] = {
        CONF_PROGRAM_MARKERS: existing_config.get(CONF_PROGRAM_MARKERS, DEFAULT_PROGRAM_MARKERS),
        CONF_ENABLE_PROGRAM_SCAN: existing_config.get(CONF_ENABLE_PROGRAM_SCAN, DEFAULT_ENABLE_PROGRAM_SCAN),
        CONF_SYSVAR_MARKERS: existing_config.get(CONF_SYSVAR_MARKERS, DEFAULT_SYSVAR_MARKERS),
        CONF_ENABLE_SYSVAR_SCAN: existing_config.get(CONF_ENABLE_SYSVAR_SCAN, DEFAULT_ENABLE_SYSVAR_SCAN),
        CONF_SYS_SCAN_INTERVAL: existing_config.get(CONF_SYS_SCAN_INTERVAL, DEFAULT_SYS_SCAN_INTERVAL),
    }
    # Update with new advanced settings input
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_SYSTEM_NOTIFICATIONS] = advanced_input[CONF_ENABLE_SYSTEM_NOTIFICATIONS]
    data[CONF_ADVANCED_CONFIG][CONF_LISTEN_ON_ALL_IP] = advanced_input[CONF_LISTEN_ON_ALL_IP]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_MQTT] = advanced_input[CONF_ENABLE_MQTT]
    data[CONF_ADVANCED_CONFIG][CONF_MQTT_PREFIX] = advanced_input[CONF_MQTT_PREFIX]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_SUB_DEVICES] = advanced_input[CONF_ENABLE_SUB_DEVICES]
    data[CONF_ADVANCED_CONFIG][CONF_DISABLE_CONFIG_PANEL] = advanced_input[CONF_DISABLE_CONFIG_PANEL]
    data[CONF_ADVANCED_CONFIG][CONF_ENABLE_LIGHT_LAST_BRIGHTNESS] = advanced_input[CONF_ENABLE_LIGHT_LAST_BRIGHTNESS]
    data[CONF_ADVANCED_CONFIG][CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE] = advanced_input[
        CONF_USE_GROUP_CHANNEL_FOR_COVER_STATE
    ]
    data[CONF_ADVANCED_CONFIG][CONF_OPTIONAL_SETTINGS] = advanced_input[CONF_OPTIONAL_SETTINGS]
    data[CONF_ADVANCED_CONFIG][CONF_COMMAND_RETRY_MAX_ATTEMPTS] = advanced_input.get(
        CONF_COMMAND_RETRY_MAX_ATTEMPTS, DEFAULT_COMMAND_RETRY_MAX_ATTEMPTS
    )
    data[CONF_ADVANCED_CONFIG][CONF_COMMAND_THROTTLE_INTERVAL] = advanced_input[CONF_COMMAND_THROTTLE_INTERVAL]
    data[CONF_ADVANCED_CONFIG][CONF_BACKUP_PATH] = advanced_input.get(CONF_BACKUP_PATH, DEFAULT_BACKUP_PATH)

    if advanced_input.get(CONF_UN_IGNORES):
        data[CONF_ADVANCED_CONFIG][CONF_UN_IGNORES] = advanced_input[CONF_UN_IGNORES]


def _get_instance_name(friendly_name: Any | None) -> str | None:
    """Return the instance name from the friendly_name."""
    if not friendly_name:
        return None
    name = str(friendly_name)
    if name.startswith("OpenCCU - "):
        return name.replace("OpenCCU - ", "")
    if name.startswith("OpenCCU "):
        return name.replace("OpenCCU ", "")
    return name


def _get_serial(model_description: Any | None) -> str | None:
    """Return the serial from the model_description."""
    if not model_description:
        return None
    model_desc = str(model_description)
    if len(model_desc) > 10:
        return model_desc[-10:].strip()
    return None
