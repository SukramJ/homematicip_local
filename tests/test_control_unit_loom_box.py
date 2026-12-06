"""Tests for the openccu-loom box-ingress connection in ControlConfig and the start-up log.

A loom entry carrying an openccu-lite box token must hand that token to
openccu-loom-client's compat ``CentralConfig`` and ``check_config`` as their
``box_*`` keyword; a direct daemon entry must hand over none, and so must an
entry still holding a box web account from an earlier release (it is sent
through reauthentication instead).
"""

from __future__ import annotations

import inspect
import logging
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from aiohomematic.exceptions import AuthFailure
from custom_components.homematicip_local.const import (
    BACKEND_CCU,
    BACKEND_LOOM,
    CONF_BACKEND,
    CONF_INSTANCE_NAME,
    CONF_LOOM_BOX_PASSWORD,
    CONF_LOOM_BOX_TOKEN,
    CONF_LOOM_BOX_USERNAME,
    CONF_LOOM_TOKEN,
    CONF_TLS,
    CONF_VERIFY_TLS,
)
from custom_components.homematicip_local.control_unit import (
    BaseControlUnit,
    ControlConfig,
    is_loom_credential_refused,
    loom_box_kwargs,
)
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

_CU = "custom_components.homematicip_local.control_unit"
_BOX_TOKEN = "olt_0123456789abcdef0123456789abcdef"
_BOX_DATA = {CONF_LOOM_BOX_TOKEN: _BOX_TOKEN}
_BOX_KWARGS = {"box_token": _BOX_TOKEN}


def _loom_data(**extra: Any) -> dict[str, Any]:
    return {
        CONF_BACKEND: BACKEND_LOOM,
        CONF_INSTANCE_NAME: "box-loom",
        CONF_HOST: "box.local",
        CONF_TLS: True,
        **extra,
    }


class TestLoomBoxKwargs:
    """The entry-data → client-keyword projection."""

    def test_box_token_maps_to_box_kwargs(self) -> None:
        assert loom_box_kwargs(data=_loom_data(**_BOX_DATA)) == _BOX_KWARGS

    def test_client_accepts_every_emitted_keyword(self) -> None:
        """Every keyword the integration emits is a declared parameter of the client's compat API.

        The client raises ``TypeError`` for an unknown ``box_*`` keyword, so a
        misspelt name here would fail every box-mode setup at runtime.
        """
        from openccu_loom_client.compat.aiohomematic.central import CentralConfig, check_config, list_ccus

        emitted = set(loom_box_kwargs(data=_loom_data(**_BOX_DATA)))
        for target in (CentralConfig.__init__, check_config, list_ccus):
            assert emitted <= set(inspect.signature(target).parameters), target

    def test_direct_entry_maps_to_nothing(self) -> None:
        assert loom_box_kwargs(data=_loom_data(**{CONF_LOOM_TOKEN: "tok"})) == {}

    def test_legacy_box_account_maps_to_nothing(self) -> None:
        legacy = {CONF_LOOM_BOX_USERNAME: "boxadmin", CONF_LOOM_BOX_PASSWORD: "boxpw"}
        assert loom_box_kwargs(data=_loom_data(**legacy)) == {}


class TestControlConfigLoomBox:
    """ControlConfig threads the box account into the client."""

    @pytest.mark.parametrize(
        ("extra", "expected"),
        [
            (_BOX_DATA, _BOX_KWARGS),
            ({CONF_LOOM_TOKEN: "tok"}, {}),
        ],
    )
    async def test_check_config_passes_box_kwargs(
        self, hass: HomeAssistant, extra: dict[str, str], expected: dict[str, str]
    ) -> None:
        loom_check_config = AsyncMock(return_value=[])
        with patch(f"{_CU}._import_loom_check_config", return_value=loom_check_config):
            await ControlConfig(hass=hass, entry_id="validate", data=_loom_data(**extra)).check_config()
        kwargs = loom_check_config.await_args.kwargs
        assert {k: v for k, v in kwargs.items() if k.startswith("box_")} == expected

    @pytest.mark.parametrize(
        ("extra", "expected"),
        [
            (_BOX_DATA, _BOX_KWARGS),
            ({CONF_LOOM_TOKEN: "tok"}, {}),
        ],
    )
    async def test_create_central_passes_box_kwargs(
        self, hass: HomeAssistant, extra: dict[str, str], expected: dict[str, str]
    ) -> None:
        loom_central_config = MagicMock()
        loom_central_config.return_value.create_central = AsyncMock(return_value=MagicMock())
        with (
            patch(f"{_CU}._import_loom_central_config", return_value=loom_central_config),
            patch(f"{_CU}.aiohttp_client.async_get_clientsession", return_value=MagicMock()),
        ):
            await ControlConfig(hass=hass, entry_id="entry", data=_loom_data(**extra)).create_central()
        kwargs = loom_central_config.call_args.kwargs
        assert {k: v for k, v in kwargs.items() if k.startswith("box_")} == expected
        assert kwargs["host"] == "box.local"


class TestLoomSessionVerifiesAsTheEntrySays:
    """The session handed to the loom client follows the entry's certificate check."""

    @pytest.mark.parametrize("verify_tls", [True, False])
    async def test_create_central_takes_the_session_matching_verify_tls(
        self, hass: HomeAssistant, verify_tls: bool
    ) -> None:
        loom_central_config = MagicMock()
        loom_central_config.return_value.create_central = AsyncMock(return_value=MagicMock())
        session = MagicMock()
        with (
            patch(f"{_CU}._import_loom_central_config", return_value=loom_central_config),
            patch(f"{_CU}.aiohttp_client.async_get_clientsession", return_value=session) as get_session,
        ):
            data = _loom_data(**_BOX_DATA, **{CONF_VERIFY_TLS: verify_tls})
            await ControlConfig(hass=hass, entry_id="entry", data=data).create_central()
        get_session.assert_called_once_with(hass, verify_ssl=verify_tls)
        kwargs = loom_central_config.call_args.kwargs
        assert kwargs["client_session"] is session
        assert kwargs["verify_tls"] is verify_tls


class TestBoxGateError:
    """Which loom-client errors send the entry through reauthentication."""

    def test_box_gate_refusals_are_gate_errors(self) -> None:
        from openccu_loom_client import LoomBoxGateError, LoomBoxTokenError

        assert is_loom_credential_refused(LoomBoxTokenError("revoked"))
        assert is_loom_credential_refused(LoomBoxGateError("no scope"))

    def test_daemon_refusals_are_refusals(self) -> None:
        from openccu_loom_client import LoomAuthError, LoomForbiddenError

        assert is_loom_credential_refused(LoomAuthError(status=401, method="GET", url="x"))
        assert is_loom_credential_refused(LoomForbiddenError(status=403, method="GET", url="x"))

    def test_other_loom_errors_are_not(self) -> None:
        from openccu_loom_client import LoomIncompatibleVersionError, LoomTransportError

        assert not is_loom_credential_refused(LoomTransportError("unreachable"))
        assert not is_loom_credential_refused(LoomIncompatibleVersionError("api"))


class TestStartCentralLoomFailures:
    """What a failed start of a loom central hands to setup.

    The compat central stops itself and re-raises when ``start()`` fails, so a
    failure swallowed here leaves the entry loaded with a stopped central: no
    devices, no retry, no reauthentication.
    """

    @staticmethod
    def _unit(error: BaseException) -> SimpleNamespace:
        return SimpleNamespace(
            _instance_name="box-loom",
            _config=SimpleNamespace(backend=BACKEND_LOOM),
            _central=SimpleNamespace(start=AsyncMock(side_effect=error)),
        )

    async def test_other_start_failure_is_logged(self, caplog: pytest.LogCaptureFixture) -> None:
        """A start failure that is no refused credential, transport error or version mismatch is logged, not raised."""
        from aiohomematic.exceptions import NoConnectionException

        with caplog.at_level(logging.WARNING, logger=_CU):
            await BaseControlUnit.start_central(self._unit(NoConnectionException("ccu down")))  # type: ignore[arg-type]
        assert any(r.getMessage().startswith("START_CENTRAL: Failed") for r in caplog.records)

    @pytest.mark.parametrize(
        "error_factory",
        [
            pytest.param(lambda m: m.LoomBoxTokenError("401"), id="box-token-refused"),
            pytest.param(lambda m: m.LoomBoxGateError("no scope"), id="box-gate"),
            pytest.param(lambda m: m.LoomAuthError(status=401, method="GET", url="x"), id="daemon-401"),
            pytest.param(lambda m: m.LoomForbiddenError(status=403, method="GET", url="x"), id="daemon-403"),
        ],
    )
    async def test_refused_credential_becomes_auth_failure(self, error_factory: Any) -> None:
        """Only another token helps, which is what reauthentication asks for."""
        import openccu_loom_client

        with pytest.raises(AuthFailure):
            await BaseControlUnit.start_central(self._unit(error_factory(openccu_loom_client)))  # type: ignore[arg-type]

    @pytest.mark.parametrize(
        "error_factory",
        [
            pytest.param(lambda m: m.LoomTransportError("unreachable"), id="daemon-unreachable"),
            pytest.param(lambda m: m.LoomIncompatibleVersionError("api 99"), id="incompatible-version"),
        ],
    )
    async def test_transport_failure_reaches_setup(self, error_factory: Any) -> None:
        """Setup maps these itself: unreachable retries, incompatible stops with an error."""
        import openccu_loom_client

        error = error_factory(openccu_loom_client)
        with pytest.raises(type(error)):
            await BaseControlUnit.start_central(self._unit(error))  # type: ignore[arg-type]


class TestStartCentralVersionLog:
    """The start-up line names the backend package whose version it shows."""

    @pytest.mark.parametrize("backend", [BACKEND_LOOM, BACKEND_CCU])
    async def test_started_line_names_the_backend_package(self, backend: str, caplog: pytest.LogCaptureFixture) -> None:
        from openccu_loom_client import __version__ as loom_client_version

        from aiohomematic import __version__ as aiohomematic_version

        unit = SimpleNamespace(
            _instance_name="Kearney",
            _config=SimpleNamespace(backend=backend),
            _central=SimpleNamespace(start=AsyncMock()),
        )
        with caplog.at_level(logging.INFO, logger=_CU):
            await BaseControlUnit.start_central(unit)  # type: ignore[arg-type]

        expected, other = (
            (f"openccu-loom-client {loom_client_version}", "aiohomematic")
            if backend == BACKEND_LOOM
            else (f"aiohomematic {aiohomematic_version}", "openccu-loom-client")
        )
        (line,) = [r.getMessage() for r in caplog.records if r.getMessage().startswith("Started central unit")]
        assert line == f"Started central unit for Kearney ({expected})"
        assert other not in line
