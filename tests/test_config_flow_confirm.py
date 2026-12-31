"""
Tests for what the setup asks before it sends, stores or changes something.

Covers the announcement of a daemon, connections without TLS, certificates that
are not trusted, a system other than the entry's own, names and prefixes in use,
and what a form shows of stored and foreign data.
"""

from __future__ import annotations

from collections.abc import Iterator
from ipaddress import ip_address
import ssl
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp
from openccu_loom_client import LoomTransportError
import pytest
from pytest_homeassistant.common import MockConfigEntry

from aiohomematic.backend_detection import BackendDetectionResult
from aiohomematic.const import Backend, Interface, SystemInformation
from aiohomematic.exceptions import AuthFailure, NoConnectionException
from custom_components.homematicip_local.config_flow import (
    CONF_LOOM_ALLOW_UNENCRYPTED,
    CONF_LOOM_CCU,
    MAX_DISCOVERY_FLOWS,
    DomainConfigFlow,
    LoomCertificateError,
    _async_probe_ccu_tls,
    _async_probe_tls_port,
    _loom_discovery_data,
    _other_ccus,
    get_domain_schema,
    get_loom_options_schema,
    get_options_schema,
    get_reauth_schema,
    get_reconfigure_schema,
)
from custom_components.homematicip_local.const import (
    BACKEND_CCU,
    BACKEND_LOOM,
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_ENABLE_MQTT,
    CONF_INSTANCE_NAME,
    CONF_LOOM_BOX_TOKEN,
    CONF_LOOM_INSTANCE_ID,
    CONF_LOOM_PORT,
    CONF_LOOM_TOKEN,
    CONF_MQTT_PREFIX,
    CONF_TLS,
    CONF_VERIFY_TLS,
    DOMAIN,
    ENTRY_MINOR_VERSION,
)
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.service_info.ssdp import SsdpServiceInfo
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

_FLOW = "custom_components.homematicip_local.config_flow"
_SETUP = "custom_components.homematicip_local.async_setup_entry"
_SERIAL = "ABC1234567"
_OTHER_SERIAL = "FFF7654321"
_CCUS = [{"name": "Home", "serial": _SERIAL, "host": "ccu.local", "model": "CCU3", "available": True}]
_OTHER_CCUS = [{**_CCUS[0], "name": "Other", "serial": _OTHER_SERIAL}]
_CENTRAL = {CONF_INSTANCE_NAME: "Home", CONF_HOST: "192.168.1.9", CONF_USERNAME: "user", CONF_PASSWORD: "pw"}
_CONNECTION = {CONF_INSTANCE_NAME: "Loom", CONF_HOST: "daemon.local", CONF_TLS: False, CONF_VERIFY_TLS: True}


def _system_information(serial: str | None) -> SystemInformation:
    return SystemInformation(available_interfaces=(), auth_enabled=True, https_redirect_enabled=False, serial=serial)


def _certificate_error() -> LoomTransportError:
    """Return what the loom client raises when the certificate of the daemon is rejected."""
    error = LoomTransportError("certificate verify failed")
    error.__cause__ = aiohttp.ClientConnectorCertificateError(
        MagicMock(), ssl.SSLCertVerificationError("self-signed certificate")
    )
    return error


def _announcement(*, number: int = 50, host: str | None = None, **properties: str) -> ZeroconfServiceInfo:
    address = ip_address(host or f"192.168.1.{number}")
    return ZeroconfServiceInfo(
        ip_address=address,
        ip_addresses=[address],
        port=8119,
        hostname="daemon.local.",
        type="_openccu-loom._tcp.local.",
        name="Loom._openccu-loom._tcp.local.",
        properties={"instance": "Loom", "tls": "0", **properties},
    )


def _entry(hass: HomeAssistant, *, loom: bool, serial: str | None = _SERIAL, **data: Any) -> MockConfigEntry:
    """Add a configured entry of one of the backends."""
    connection = (
        {CONF_BACKEND: BACKEND_LOOM, CONF_HOST: "daemon.local", CONF_LOOM_PORT: 8119, CONF_LOOM_TOKEN: "stored-token"}
        if loom
        else {
            CONF_BACKEND: BACKEND_CCU,
            CONF_HOST: "ccu.local",
            CONF_USERNAME: "user",
            CONF_PASSWORD: "stored-password",
            "interface": {Interface.HMIP_RF: {"port": 42010}},
        }
    )
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=serial,
        title="Home",
        version=DomainConfigFlow.VERSION,
        minor_version=ENTRY_MINOR_VERSION,
        data={
            CONF_INSTANCE_NAME: "Home",
            CONF_TLS: True,
            CONF_VERIFY_TLS: False,
            CONF_ADVANCED_CONFIG: {},
            **connection,
            **data,
        },
    )
    entry.add_to_hass(hass)
    entry.runtime_data = MagicMock()
    entry.runtime_data.central.query_facade.get_un_ignore_candidates.return_value = []
    return entry


@pytest.fixture(autouse=True)
def loom_probe() -> Iterator[AsyncMock]:
    """Answer every probe as a daemon that does not describe itself."""
    from openccu_loom_client import DaemonProbe, ProbeOutcome

    answer = DaemonProbe(
        reached=ProbeOutcome.DAEMON, api_version="13.4.0", deployment_kind=None, login_paths=frozenset()
    )
    with patch("openccu_loom_client.probe_daemon", AsyncMock(return_value=answer)) as probe:
        yield probe


@pytest.fixture(autouse=True)
def list_ccus() -> Iterator[AsyncMock]:
    """Stand in for the daemon's list of CCUs."""
    with (
        patch(f"{_FLOW}._async_loom_list_ccus", AsyncMock(return_value=_CCUS)) as mock,
        patch(f"{_FLOW}._async_browse_loom_daemons", AsyncMock(return_value=[])),
        patch(_SETUP, return_value=True),
    ):
        yield mock


@pytest.fixture(autouse=True)
def tls_probe() -> Iterator[AsyncMock]:
    """Stand in for the handshake with the CCU: encrypted, certificate not trusted."""
    with patch(f"{_FLOW}._async_probe_ccu_tls", AsyncMock(return_value=False)) as mock:
        yield mock


@pytest.fixture(autouse=True)
def detect() -> Iterator[AsyncMock]:
    """Stand in for the backend detection."""

    async def answer(**kwargs: Any) -> BackendDetectionResult:
        return BackendDetectionResult(
            backend=Backend.CCU,
            available_interfaces=(Interface.HMIP_RF,),
            detected_port=42010,
            tls=True,
            host=kwargs["host"],
            version="3.0.0",
            auth_enabled=True,
            https_redirect_enabled=False,
        )

    with patch(f"{_FLOW}._async_detect_backend", AsyncMock(side_effect=answer)) as mock:
        yield mock


@pytest.fixture(autouse=True)
def validate() -> Iterator[AsyncMock]:
    """Stand in for the sign-in to the CCU."""
    with patch(
        f"{_FLOW}._async_validate_config_and_get_system_information",
        AsyncMock(return_value=_system_information(_SERIAL)),
    ) as mock:
        yield mock


async def _configure(hass: HomeAssistant, result: Any, user_input: dict[str, Any] | None) -> Any:
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)
    while result["type"] in (FlowResultType.SHOW_PROGRESS, FlowResultType.SHOW_PROGRESS_DONE):
        await hass.async_block_till_done()
        result = await hass.config_entries.flow.async_configure(result["flow_id"])
    await hass.async_block_till_done()
    return result


async def _announce(hass: HomeAssistant, info: ZeroconfServiceInfo) -> Any:
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_ZEROCONF}, data=info
    )


async def _open_step(hass: HomeAssistant, step_id: str) -> Any:
    menu = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    return await _configure(hass, menu, {"next_step_id": step_id})


async def _setup_ccu(hass: HomeAssistant, **central: Any) -> Any:
    """Go through the CCU setup up to the finish."""
    result = await _configure(hass, await _open_step(hass, "central"), {**_CENTRAL, **central})
    assert result["step_id"] == "interface"
    result = await _configure(hass, result, {})
    assert result["type"] is FlowResultType.MENU
    return await _configure(hass, result, {"next_step_id": "finish_setup"})


async def _setup_loom(hass: HomeAssistant, **connection: Any) -> Any:
    form = await _configure(hass, await _open_step(hass, "loom"), {**_CONNECTION, **connection})
    assert form["step_id"] == "loom_credentials"
    return await _configure(hass, form, {CONF_LOOM_TOKEN: "tok"})


async def _open_options(hass: HomeAssistant, entry: MockConfigEntry, step_id: str) -> Any:
    menu = await hass.config_entries.options.async_init(entry.entry_id)
    return await hass.config_entries.options.async_configure(menu["flow_id"], {"next_step_id": step_id})


async def _submit_options(hass: HomeAssistant, result: Any, user_input: dict[str, Any]) -> Any:
    result = await hass.config_entries.options.async_configure(result["flow_id"], user_input)
    await hass.async_block_till_done()
    return result


class TestAnnouncedDaemon:
    """A daemon announcement comes from anybody in the network."""

    async def test_a_daemon_is_contacted_only_after_the_user_agreed(
        self, hass: HomeAssistant, loom_probe: AsyncMock
    ) -> None:
        card = await _announce(hass, _announcement())
        assert card["step_id"] == "loom_discovery_confirm"
        assert card["description_placeholders"] == {"name": "Loom", "address": "192.168.1.50:8119"}
        loom_probe.assert_not_awaited()
        form = await _configure(hass, card, {})
        assert form["step_id"] == "loom_token"
        loom_probe.assert_awaited()

    @pytest.mark.parametrize("path", ["@other.host/api", "/api?x=", "/api#", ":1/", "/a\\b", "/a\n"])
    async def test_a_path_that_leads_elsewhere_is_refused(self, hass: HomeAssistant, path: str) -> None:
        result = await _announce(hass, _announcement(path=path))
        assert (result["type"], result["reason"]) == (FlowResultType.ABORT, "invalid_discovery_info")

    async def test_loopback_is_refused(self, hass: HomeAssistant) -> None:
        result = await _announce(hass, _announcement(host="127.0.0.1"))
        assert (result["type"], result["reason"]) == (FlowResultType.ABORT, "invalid_discovery_info")

    async def test_name_and_address_are_shown_as_text(self, hass: HomeAssistant) -> None:
        """A name cannot place a link or a line of its own into the dialog."""
        card = await _announce(hass, _announcement(instance="[Update](https://x.example)\n# Now"))
        name = card["description_placeholders"]["name"]
        assert "](" not in name
        assert "\n" not in name
        assert "://" not in name

    async def test_the_number_of_open_cards_is_limited(
        self, hass: HomeAssistant, discovery_info: SsdpServiceInfo
    ) -> None:
        for number in range(MAX_DISCOVERY_FLOWS):
            assert (await _announce(hass, _announcement(number=number + 1)))["type"] is FlowResultType.FORM
        result = await _announce(hass, _announcement(number=200))
        assert (result["type"], result["reason"]) == (FlowResultType.ABORT, "too_many_discoveries")
        # A CCU found over SSDP is counted on its own.
        ccu = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_SSDP}, data=discovery_info
        )
        assert ccu["step_id"] == "central"

    async def test_too_many_ccus(self, hass: HomeAssistant, discovery_info: SsdpServiceInfo) -> None:
        with patch(f"{_FLOW}.MAX_DISCOVERY_FLOWS", 0):
            result = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_SSDP}, data=discovery_info
            )
        assert (result["type"], result["reason"]) == (FlowResultType.ABORT, "too_many_discoveries")

    def test_usable_paths(self) -> None:
        for path, expected in ((None, "/api/v1"), ("/addons/loom/api/v1", "/addons/loom/api/v1")):
            properties = {"path": path} if path else {}
            data = _loom_discovery_data(host="daemon.local", port=1, name="n", properties=properties)
            assert data is not None
            assert data["loom_base_path"] == expected


class TestUntrustedCertificate:
    """A rejected certificate never leads to a connection without TLS."""

    async def test_announced_daemon_continues_on_the_manual_form(
        self, hass: HomeAssistant, loom_probe: AsyncMock
    ) -> None:
        answer = loom_probe.return_value
        loom_probe.side_effect = _certificate_error()
        daemon_id = "a" * 32
        card = await _announce(hass, _announcement(id=daemon_id))
        form = await _configure(hass, card, {})
        assert form["step_id"] == "loom"
        assert form["errors"] == {"base": "loom_certificate"}
        assert {call.kwargs["tls"] for call in loom_probe.await_args_list} == {True}

        loom_probe.side_effect = None
        loom_probe.return_value = answer
        form = await _configure(
            hass,
            form,
            {
                CONF_INSTANCE_NAME: "Loom",
                CONF_HOST: "192.168.1.50",
                CONF_LOOM_PORT: 8119,
                CONF_TLS: True,
                CONF_VERIFY_TLS: False,
            },
        )
        assert form["step_id"] == "loom_credentials"
        assert form["description_placeholders"]["address"].replace("\u200b", "") == "https://192.168.1.50:8119"
        done = await _configure(hass, form, {CONF_LOOM_TOKEN: "tok"})
        assert done["type"] is FlowResultType.CREATE_ENTRY
        assert (done["data"][CONF_TLS], done["data"][CONF_VERIFY_TLS]) == (True, False)
        assert done["data"][CONF_LOOM_INSTANCE_ID] == daemon_id

    async def test_manual_form_tells_the_certificate_from_a_lost_connection(
        self, hass: HomeAssistant, loom_probe: AsyncMock
    ) -> None:
        loom_probe.side_effect = _certificate_error()
        form = await _configure(hass, await _open_step(hass, "loom"), _CONNECTION)
        assert (form["step_id"], form["errors"]) == ("loom", {"base": "loom_certificate"})
        assert {call.kwargs["tls"] for call in loom_probe.await_args_list} == {True}

    def test_the_error_is_no_client_error(self) -> None:
        """Nothing that handles an unreachable daemon takes the certificate for one."""
        from openccu_loom_client.exceptions import BaseLoomException

        assert not issubclass(LoomCertificateError, BaseLoomException)


class TestDaemonWithoutTls:
    """A daemon on plain HTTP works, once the user agreed."""

    async def test_announced(self, hass: HomeAssistant, loom_probe: AsyncMock, list_ccus: AsyncMock) -> None:
        plain = loom_probe.return_value

        async def only_plain(**kwargs: Any) -> Any:
            if kwargs["tls"]:
                raise LoomTransportError("no TLS here")
            return plain

        loom_probe.side_effect = only_plain
        form = await _configure(hass, await _announce(hass, _announcement()), {})
        assert form["description_placeholders"]["address"].replace("\u200b", "") == "http://192.168.1.50:8119"
        refused = await _configure(hass, form, {CONF_LOOM_TOKEN: "tok", CONF_LOOM_ALLOW_UNENCRYPTED: False})
        assert refused["errors"] == {"base": "loom_unencrypted"}
        list_ccus.assert_not_awaited()
        done = await _configure(hass, refused, {CONF_LOOM_TOKEN: "tok", CONF_LOOM_ALLOW_UNENCRYPTED: True})
        assert done["type"] is FlowResultType.CREATE_ENTRY
        assert done["data"][CONF_TLS] is False
        assert CONF_LOOM_ALLOW_UNENCRYPTED not in done["data"]

    async def test_no_question_with_tls(self, hass: HomeAssistant) -> None:
        form = await _configure(hass, await _open_step(hass, "loom"), {**_CONNECTION, CONF_TLS: True})
        assert CONF_LOOM_ALLOW_UNENCRYPTED not in form["data_schema"].schema

    async def test_pairing_waits_for_the_answer_too(self, hass: HomeAssistant, loom_probe: AsyncMock) -> None:
        plain = loom_probe.return_value

        async def only_plain(**kwargs: Any) -> Any:
            if kwargs["tls"]:
                raise LoomTransportError("no TLS here")
            return plain

        loom_probe.side_effect = only_plain
        form = await _configure(hass, await _open_step(hass, "loom"), _CONNECTION)
        with patch("openccu_loom_client.start_pairing", AsyncMock()) as start:
            result = await _configure(hass, form, {"loom_pair": True, CONF_LOOM_ALLOW_UNENCRYPTED: False})
        assert result["errors"] == {"base": "loom_unencrypted"}
        start.assert_not_awaited()


class TestCcuWithoutTls:
    """The password goes over an encrypted connection unless the user agrees to another."""

    async def test_a_ccu_with_tls_asks_nothing(self, hass: HomeAssistant, detect: AsyncMock) -> None:
        done = await _setup_ccu(hass)
        assert done["type"] is FlowResultType.CREATE_ENTRY
        assert (done["data"][CONF_TLS], done["data"][CONF_VERIFY_TLS]) == (True, False)
        assert detect.await_args.kwargs["verify_tls"] is False
        assert detect.await_args.kwargs["allow_unencrypted"] is False

    async def test_a_changed_host_is_probed_again(
        self, hass: HomeAssistant, tls_probe: AsyncMock, detect: AsyncMock
    ) -> None:
        """The consent belongs to one address."""
        tls_probe.return_value = None
        flow_id = (await _open_step(hass, "central"))["flow_id"]
        asked = await _configure(hass, {"flow_id": flow_id}, _CENTRAL)
        assert asked["step_id"] == "central_unencrypted"
        flow = hass.config_entries.flow._progress[flow_id]  # pylint: disable=protected-access
        flow._unencrypted_host = "another.host"  # pylint: disable=protected-access
        await flow.async_step_central(_CENTRAL)
        await hass.async_block_till_done()
        detect.assert_not_awaited()

    async def test_a_failed_detection_still_proposes_tls(self, hass: HomeAssistant, detect: AsyncMock) -> None:
        detect.side_effect = AuthFailure("wrong password")
        form = await _configure(hass, await _open_step(hass, "central"), _CENTRAL)
        assert form["step_id"] == "interface"
        assert {str(key): key.default() for key in form["data_schema"].schema}[CONF_TLS] is True

    async def test_a_trusted_certificate_is_checked_from_then_on(
        self, hass: HomeAssistant, tls_probe: AsyncMock, detect: AsyncMock
    ) -> None:
        tls_probe.return_value = True
        done = await _setup_ccu(hass)
        assert (done["data"][CONF_TLS], done["data"][CONF_VERIFY_TLS]) == (True, True)
        assert detect.await_args.kwargs["verify_tls"] is True

    async def test_an_answer_without_tls_is_not_used_silently(self, hass: HomeAssistant, detect: AsyncMock) -> None:
        """TLS answered the handshake, but the CCU was found without it."""

        async def plain(**kwargs: Any) -> BackendDetectionResult:
            return BackendDetectionResult(
                backend=Backend.CCU,
                available_interfaces=(Interface.HMIP_RF,),
                detected_port=2010,
                tls=False,
                host=kwargs["host"],
                version="3.0.0",
                auth_enabled=True,
                https_redirect_enabled=False,
            )

        detect.side_effect = plain
        asked = await _configure(hass, await _open_step(hass, "central"), _CENTRAL)
        assert asked["step_id"] == "central_unencrypted"
        form = await _configure(hass, asked, {})
        assert form["step_id"] == "interface"

    async def test_an_invalid_host_is_not_contacted(
        self, hass: HomeAssistant, tls_probe: AsyncMock, detect: AsyncMock
    ) -> None:
        await _configure(hass, await _open_step(hass, "central"), {**_CENTRAL, CONF_HOST: "user@other/path"})
        tls_probe.assert_not_awaited()
        detect.assert_not_awaited()

    async def test_the_user_is_asked_before_the_password_is_sent(
        self, hass: HomeAssistant, tls_probe: AsyncMock, detect: AsyncMock
    ) -> None:
        tls_probe.return_value = None
        asked = await _configure(hass, await _open_step(hass, "central"), _CENTRAL)
        assert asked["step_id"] == "central_unencrypted"
        assert asked["description_placeholders"] == {CONF_HOST: "192.168.1.9"}
        detect.assert_not_awaited()
        form = await _configure(hass, asked, {})
        assert form["step_id"] == "interface"
        detect.assert_awaited_once()
        assert detect.await_args.kwargs["allow_unencrypted"] is True


class TestTlsHandshake:
    """The handshake that tells whether a CCU offers TLS carries no credential."""

    @pytest.mark.parametrize(
        ("outcome", "expected"),
        [
            pytest.param(None, True, id="trusted"),
            pytest.param(ssl.SSLCertVerificationError("self-signed"), False, id="not-trusted"),
            pytest.param(ssl.SSLError("wrong version number"), None, id="no-tls"),
            pytest.param(ConnectionRefusedError(), None, id="closed"),
            pytest.param(TimeoutError(), None, id="silent"),
        ],
    )
    async def test_one_port(self, outcome: Exception | None, expected: bool | None) -> None:
        writer = MagicMock()
        connect = AsyncMock(side_effect=outcome, return_value=(MagicMock(), writer))
        with patch(f"{_FLOW}.asyncio.open_connection", connect):
            assert await _async_probe_tls_port(host="ccu.local", port=42010) is expected
        writer.write.assert_not_called()
        assert writer.close.called is (expected is True)

    @pytest.mark.parametrize(
        ("ports", "expected"),
        [
            pytest.param({}, None, id="nothing"),
            pytest.param({443: True}, None, id="only the web interface"),
            pytest.param({42010: True}, True, id="trusted"),
            pytest.param({42010: True, 443: False}, False, id="web interface not trusted"),
            pytest.param({42010: True, 42001: False}, False, id="one port not trusted"),
        ],
    )
    async def test_the_ports_together(
        self, tls_probe: AsyncMock, ports: dict[int, bool], expected: bool | None
    ) -> None:
        async def answer(*, host: str, port: int) -> bool | None:
            return ports.get(port)

        with patch(f"{_FLOW}._async_probe_tls_port", answer):
            assert await _async_probe_ccu_tls(host="ccu.local") is expected


class TestBackendSwitch:
    """An existing entry changes its backend only after the user agreed."""

    async def test_the_entry_is_gone_meanwhile(self, hass: HomeAssistant) -> None:
        entry = _entry(hass, loom=False)
        asked = await _setup_loom(hass)
        await hass.config_entries.async_remove(entry.entry_id)
        done = await _configure(hass, asked, {})
        assert (done["type"], done["reason"]) == (FlowResultType.ABORT, "reconfigure_failed")

    async def test_to_the_ccu(self, hass: HomeAssistant) -> None:
        entry = _entry(hass, loom=True)
        before = dict(entry.data)
        asked = await _setup_ccu(hass)
        assert asked["step_id"] == "backend_switch"
        assert asked["description_placeholders"] == {
            "name": "Home",
            "serial": _SERIAL,
            "old": "openccu-loom daemon.local:8119",
            "new": "CCU 192.168.1.9",
        }
        assert dict(entry.data) == before
        done = await _configure(hass, asked, {})
        assert done["reason"] == "backend_switched"
        assert entry.data[CONF_BACKEND] == BACKEND_CCU
        assert CONF_LOOM_TOKEN not in entry.data

    async def test_to_the_daemon(self, hass: HomeAssistant) -> None:
        entry = _entry(hass, loom=False)
        before = dict(entry.data)
        asked = await _setup_loom(hass)
        assert asked["step_id"] == "backend_switch"
        assert dict(entry.data) == before
        done = await _configure(hass, asked, {})
        assert done["reason"] == "backend_switched"
        assert entry.data[CONF_BACKEND] == BACKEND_LOOM
        assert CONF_PASSWORD not in entry.data


class TestOptionsReachAnotherCcu:
    """The options keep the serial of the entry unless the user confirms a move."""

    async def test_a_confirmed_move(self, hass: HomeAssistant, validate: AsyncMock) -> None:
        entry = _entry(hass, loom=False)
        validate.return_value = _system_information(_OTHER_SERIAL)
        asked = await _submit_options(
            hass, await _open_options(hass, entry, "connection"), {CONF_HOST: "new.local", CONF_USERNAME: "user"}
        )
        assert asked["step_id"] == "move"
        assert asked["description_placeholders"] == {
            "name": "Home",
            "old_serial": _SERIAL,
            "new_serial": _OTHER_SERIAL,
        }
        assert (entry.unique_id, entry.data[CONF_HOST]) == (_SERIAL, "ccu.local")
        done = await _submit_options(hass, asked, {})
        assert done["type"] is FlowResultType.CREATE_ENTRY
        assert (entry.unique_id, entry.data[CONF_HOST]) == (_OTHER_SERIAL, "new.local")

    @pytest.mark.parametrize("serial", [None, "unknown", "abc_SN0815", _SERIAL, _SERIAL.lower()])
    async def test_an_answer_that_names_no_other_system(
        self, hass: HomeAssistant, validate: AsyncMock, serial: str | None
    ) -> None:
        entry = _entry(hass, loom=False)
        validate.return_value = _system_information(serial)
        done = await _submit_options(
            hass, await _open_options(hass, entry, "connection"), {CONF_HOST: "new.local", CONF_USERNAME: "user"}
        )
        assert done["type"] is FlowResultType.CREATE_ENTRY
        assert (entry.unique_id, entry.data[CONF_HOST]) == (_SERIAL, "new.local")

    async def test_an_entry_without_a_serial_takes_it_over(self, hass: HomeAssistant) -> None:
        entry = _entry(hass, loom=False, serial=None)
        await _submit_options(
            hass, await _open_options(hass, entry, "connection"), {CONF_HOST: "ccu.local", CONF_USERNAME: "user"}
        )
        assert entry.unique_id == _SERIAL

    async def test_the_ccu_of_another_entry(self, hass: HomeAssistant, validate: AsyncMock) -> None:
        entry = _entry(hass, loom=False)
        _entry(hass, loom=False, serial=_OTHER_SERIAL)
        validate.return_value = _system_information(_OTHER_SERIAL)
        result = await _submit_options(
            hass, await _open_options(hass, entry, "connection"), {CONF_HOST: "new.local", CONF_USERNAME: "user"}
        )
        assert (result["type"], result["reason"]) == (FlowResultType.ABORT, "already_configured")
        assert (entry.unique_id, entry.data[CONF_HOST]) == (_SERIAL, "ccu.local")


class TestDaemonServesOtherCcus:
    """An entry whose daemon does not serve its CCU changes only after the user agreed."""

    _INPUT = {CONF_HOST: "new.local", CONF_LOOM_PORT: 8119, CONF_TLS: True, CONF_VERIFY_TLS: False}

    async def test_a_box_that_does_not_answer_keeps_the_paired_token(
        self, hass: HomeAssistant, list_ccus: AsyncMock
    ) -> None:
        list_ccus.side_effect = NoConnectionException("restarting")
        result, entry = await self._pair_box(hass)
        assert result["reason"] == "reauth_successful"
        assert entry.data[CONF_LOOM_BOX_TOKEN] == "olt_new"

    async def test_box_reauth(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        list_ccus.return_value = _OTHER_CCUS
        asked, entry = await self._pair_box(hass)
        assert asked["step_id"] == "loom_other_ccu"
        assert entry.data[CONF_LOOM_BOX_TOKEN] == "olt_old"
        done = await _configure(hass, asked, {})
        assert done["reason"] == "reauth_successful"
        assert entry.data[CONF_LOOM_BOX_TOKEN] == "olt_new"

    async def test_options(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        entry = _entry(hass, loom=True)
        list_ccus.return_value = _OTHER_CCUS
        asked = await _submit_options(hass, await _open_options(hass, entry, "loom_connection"), self._INPUT)
        assert asked["step_id"] == "loom_other_ccu"
        assert entry.data[CONF_HOST] == "daemon.local"
        done = await _submit_options(hass, asked, {})
        assert done["type"] is FlowResultType.CREATE_ENTRY
        assert entry.data[CONF_HOST] == "new.local"

    async def test_reauth(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        entry = _entry(hass, loom=True)
        list_ccus.return_value = _OTHER_CCUS
        asked = await _configure(hass, await entry.start_reauth_flow(hass), {CONF_LOOM_TOKEN: "new-token"})
        assert asked["step_id"] == "loom_other_ccu"
        assert entry.data[CONF_LOOM_TOKEN] == "stored-token"

    async def test_reconfigure(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        entry = _entry(hass, loom=True)
        list_ccus.return_value = _OTHER_CCUS
        asked = await _configure(hass, await entry.start_reconfigure_flow(hass), self._INPUT)
        assert asked["step_id"] == "loom_other_ccu"
        assert asked["description_placeholders"] == {
            "name": "Home",
            "serial": _SERIAL,
            "centrals": f"Other ({_OTHER_SERIAL})",
        }
        assert entry.data[CONF_HOST] == "daemon.local"
        done = await _configure(hass, asked, {})
        assert done["reason"] == "reconfigure_successful"
        assert entry.data[CONF_HOST] == "new.local"

    async def test_the_entry_is_gone_meanwhile(self, hass: HomeAssistant, list_ccus: AsyncMock) -> None:
        entry = _entry(hass, loom=True)
        list_ccus.return_value = _OTHER_CCUS
        asked = await _configure(hass, await entry.start_reconfigure_flow(hass), self._INPUT)
        flow = hass.config_entries.flow._progress[asked["flow_id"]]  # pylint: disable=protected-access
        with patch.object(hass.config_entries, "async_get_entry", return_value=None):
            assert (await flow.async_step_loom_other_ccu({}))["reason"] == "reconfigure_failed"
            assert (await flow._async_finish_box_reauth(box_token="t"))["reason"] == "reauth_failed"  # pylint: disable=protected-access

    @pytest.mark.parametrize(
        ("ccus", "serial", "other"),
        [
            pytest.param(_CCUS, _SERIAL.lower(), False, id="own serial"),
            pytest.param([{**_OTHER_CCUS[0], "key_serial": _SERIAL}], _SERIAL, False, id="moved to new hardware"),
            pytest.param([], _SERIAL, False, id="no answer"),
            pytest.param([*_OTHER_CCUS, {"name": "b", "serial": ""}], _SERIAL, False, id="one still connecting"),
            pytest.param(_OTHER_CCUS, None, False, id="entry without a serial"),
            pytest.param(_OTHER_CCUS, _SERIAL, True, id="another ccu"),
        ],
    )
    def test_which_answers_name_another_ccu(self, ccus: list[dict[str, Any]], serial: str | None, other: bool) -> None:
        assert (_other_ccus(ccus=ccus, serial=serial) is not None) is other

    async def _pair_box(self, hass: HomeAssistant) -> tuple[Any, MockConfigEntry]:
        entry = _entry(hass, loom=True, loom_token=None, **{CONF_LOOM_BOX_TOKEN: "olt_old"})
        form = await entry.start_reauth_flow(hass)
        assert form["step_id"] == "reauth_loom_box"
        flow = hass.config_entries.flow._progress[form["flow_id"]]  # pylint: disable=protected-access
        with patch.object(
            type(flow),
            "async_step_reauth_loom_box",
            lambda flow_self, user_input=None: flow_self._async_finish_box_reauth(box_token="olt_new"),
        ):
            return await _configure(hass, form, {}), entry


class TestInstanceName:
    """Two entries with one name would share the files and the registration of the central."""

    async def test_a_ccu_with_the_name_of_another_entry(self, hass: HomeAssistant, validate: AsyncMock) -> None:
        _entry(hass, loom=False, serial=_OTHER_SERIAL)
        form = await _setup_ccu(hass, **{CONF_INSTANCE_NAME: "home"})
        assert form["step_id"] == "central"
        assert form["errors"] == {CONF_INSTANCE_NAME: "instance_name_in_use"}

    async def test_a_daemon_ccu_gets_a_free_name(self, hass: HomeAssistant) -> None:
        _entry(hass, loom=False, serial=_OTHER_SERIAL)
        done = await _setup_loom(hass, **{CONF_INSTANCE_NAME: "Home"})
        assert (done["title"], done["data"][CONF_INSTANCE_NAME]) == ("Home 2", "Home 2")

    async def test_a_discovered_ccu_gets_a_free_name(
        self, hass: HomeAssistant, discovery_info: SsdpServiceInfo
    ) -> None:
        async def proposed() -> str:
            form = await hass.config_entries.flow.async_init(
                DOMAIN, context={"source": config_entries.SOURCE_SSDP}, data=discovery_info
            )
            hass.config_entries.flow.async_abort(form["flow_id"])
            return next(key.default() for key in form["data_schema"].schema if key == CONF_INSTANCE_NAME)

        name = await proposed()
        _entry(hass, loom=False, serial=_OTHER_SERIAL, **{CONF_INSTANCE_NAME: name})
        assert await proposed() == f"{name} 2"

    async def test_existing_entries_with_one_name_stay_editable(self, hass: HomeAssistant) -> None:
        entry = _entry(hass, loom=False)
        _entry(hass, loom=False, serial=_OTHER_SERIAL)
        done = await _submit_options(
            hass, await _open_options(hass, entry, "connection"), {CONF_HOST: "new.local", CONF_USERNAME: "user"}
        )
        assert done["type"] is FlowResultType.CREATE_ENTRY
        assert entry.data[CONF_HOST] == "new.local"


class TestMqttPrefix:
    """The topics do not name the CCU, so each entry needs its own prefix."""

    _MQTT = {CONF_ENABLE_MQTT: True, CONF_MQTT_PREFIX: "jack", "optional_settings": []}

    async def test_options(self, hass: HomeAssistant) -> None:
        entry = _entry(hass, loom=False)
        _entry(hass, loom=False, serial=_OTHER_SERIAL, **{CONF_ADVANCED_CONFIG: self._MQTT})
        form = await _open_options(hass, entry, "advanced_settings")
        result = await _submit_options(hass, form, self._MQTT)
        assert result["errors"] == {CONF_MQTT_PREFIX: "mqtt_prefix_in_use"}
        assert result["description_placeholders"]["other"] == "Home"
        assert entry.data[CONF_ADVANCED_CONFIG] == {}

    async def test_setup(self, hass: HomeAssistant) -> None:
        _entry(hass, loom=False, serial=_OTHER_SERIAL, **{CONF_ADVANCED_CONFIG: self._MQTT})
        central = {**_CENTRAL, CONF_INSTANCE_NAME: "Second"}
        form = await _configure(hass, await _open_step(hass, "central"), central)
        menu = await _configure(hass, form, {})
        form = await _configure(hass, menu, {"next_step_id": "configure_advanced"})
        user_input = {**self._MQTT, "program_markers": [], "sysvar_markers": []}
        result = await _configure(hass, form, user_input)
        assert (result["step_id"], result["errors"]) == ("advanced", {CONF_MQTT_PREFIX: "mqtt_prefix_in_use"})
        done = await _configure(hass, result, {**user_input, CONF_MQTT_PREFIX: "second"})
        assert done["type"] is FlowResultType.CREATE_ENTRY


class TestStoredSecrets:
    """A form does not carry a stored password or token to the browser."""

    async def test_an_empty_field_keeps_the_password(self, hass: HomeAssistant, validate: AsyncMock) -> None:
        entry = _entry(hass, loom=False)
        await _submit_options(
            hass, await _open_options(hass, entry, "connection"), {CONF_HOST: "new.local", CONF_USERNAME: "user"}
        )
        assert entry.data[CONF_PASSWORD] == "stored-password"

        result = await _configure(hass, await entry.start_reauth_flow(hass), {CONF_USERNAME: "user"})
        assert result["reason"] == "reauth_successful"
        assert entry.data[CONF_PASSWORD] == "stored-password"

        form = await _configure(
            hass, await entry.start_reconfigure_flow(hass), {CONF_HOST: "third.local", CONF_USERNAME: "user"}
        )
        assert form["step_id"] == "reconfigure_interface"
        await _configure(hass, form, {})
        assert (entry.data[CONF_HOST], entry.data[CONF_PASSWORD]) == ("third.local", "stored-password")

    async def test_an_empty_field_keeps_the_token(self, hass: HomeAssistant) -> None:
        entry = _entry(hass, loom=True)
        form = await _open_options(hass, entry, "loom_connection")
        await _submit_options(
            hass, form, {CONF_HOST: "new.local", CONF_TLS: True, CONF_VERIFY_TLS: True, CONF_LOOM_TOKEN: ""}
        )
        assert (entry.data[CONF_HOST], entry.data[CONF_LOOM_TOKEN]) == ("new.local", "stored-token")

    def test_no_schema_has_a_secret(self) -> None:
        data = {
            **_CENTRAL,
            CONF_BACKEND: BACKEND_LOOM,
            CONF_PASSWORD: "stored-password",
            CONF_LOOM_TOKEN: "stored-token",
        }
        box = {**data, CONF_LOOM_BOX_TOKEN: "stored-box-token"}
        for schema in (
            get_domain_schema(data=data),
            get_options_schema(data=data),
            get_reconfigure_schema(data=data),
            get_reauth_schema(data=data),
            get_loom_options_schema(data=data),
            get_loom_options_schema(data=box),
        ):
            defaults = [key.default() for key in schema.schema if callable(getattr(key, "default", None))]
            assert not [value for value in defaults if "stored-" in str(value)]


async def test_foreign_error_text_stays_text(hass: HomeAssistant, list_ccus: AsyncMock) -> None:
    """The text of an error a daemon sent cannot place a link into the dialog."""
    list_ccus.side_effect = NoConnectionException("[sign in](https://x.example)")
    entry = _entry(hass, loom=True)
    form = await _configure(hass, await entry.start_reauth_flow(hass), {CONF_LOOM_TOKEN: "new-token"})
    assert form["errors"] == {"base": "cannot_connect"}
    assert "](" not in form["description_placeholders"]["invalid_items"]


async def test_reauth_uses_the_connection_of_the_entry(hass: HomeAssistant, loom_probe: AsyncMock) -> None:
    """An entry without its own setting is asked over TLS with the certificate checked, as setup does."""
    entry = _entry(hass, loom=True)
    data = {key: value for key, value in entry.data.items() if key not in (CONF_TLS, CONF_VERIFY_TLS)}
    hass.config_entries.async_update_entry(entry, data=data)
    await entry.start_reauth_flow(hass)
    kwargs = loom_probe.await_args.kwargs
    assert (kwargs["tls"], kwargs["verify_tls"]) == (True, True)


async def test_rejected_token_still_fails(hass: HomeAssistant, list_ccus: AsyncMock) -> None:
    """The question about another CCU does not hide a rejected token."""
    list_ccus.side_effect = AuthFailure("no")
    entry = _entry(hass, loom=True)
    form = await _configure(hass, await entry.start_reauth_flow(hass), {CONF_LOOM_TOKEN: "new-token"})
    assert form["errors"] == {"base": "invalid_auth"}


async def test_second_ccu_of_a_daemon_is_chosen(hass: HomeAssistant, list_ccus: AsyncMock) -> None:
    """The selection step names the CCUs of the daemon."""
    list_ccus.return_value = [*_CCUS, *_OTHER_CCUS]
    form = await _setup_loom(hass)
    assert form["step_id"] == "loom_select_ccu"
    done = await _configure(hass, form, {CONF_LOOM_CCU: _OTHER_SERIAL})
    assert done["result"].unique_id == _OTHER_SERIAL


async def test_progress_shows_foreign_text_as_text() -> None:
    """The progress dialog of a pairing shows the host as text, too."""
    flow = DomainConfigFlow()
    task = MagicMock()
    result = flow.async_show_progress(
        step_id="loom_pair",
        progress_action="pair",
        progress_task=task,
        description_placeholders={CONF_HOST: "[a](https://x.example)"},
    )
    assert "](" not in result["description_placeholders"][CONF_HOST]
