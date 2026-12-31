"""Tests for the device icon proxy."""

from __future__ import annotations

from collections.abc import AsyncIterator
from types import SimpleNamespace
from typing import Any, Self
from unittest.mock import MagicMock, patch

from aiohttp import web
import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.homematicip_local.const import DOMAIN
from custom_components.homematicip_local.device_icon import DeviceIconView
from homeassistant.core import HomeAssistant

_PNG = b"\x89PNG\r\n\x1a\n" + b"picture"
_SESSION = "custom_components.homematicip_local.device_icon.aiohttp_client.async_get_clientsession"


class _Response:
    """The answer of the CCU."""

    def __init__(self, *, body: bytes = _PNG, status: int = 200) -> None:
        self.status = status
        self.content_type = "text/html"
        self.content = SimpleNamespace(iter_chunked=self._chunks)
        self._body = body

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def read(self) -> bytes:
        return self._body

    async def _chunks(self, size: int) -> AsyncIterator[bytes]:
        for start in range(0, len(self._body), size):
            yield self._body[start : start + size]


def _add_entry(hass: HomeAssistant, *, domain: str = DOMAIN) -> MockConfigEntry:
    entry = MockConfigEntry(domain=domain)
    entry.add_to_hass(hass)
    entry.runtime_data = MagicMock()
    entry.runtime_data.central.url = "https://ccu.local"
    entry.runtime_data.central.config.verify_tls = True
    return entry


async def _get(hass: HomeAssistant, entry: MockConfigEntry, answer: Any) -> tuple[web.Response, MagicMock]:
    session = MagicMock()
    session.get = MagicMock(side_effect=answer) if isinstance(answer, Exception) else MagicMock(return_value=answer)
    request = MagicMock()
    request.app = {"hass": hass}
    with patch(_SESSION, return_value=session):
        return await DeviceIconView().get(request, entry.entry_id, "one.png"), session


async def test_picture_is_passed_on_as_png(hass: HomeAssistant) -> None:
    """The type the CCU declares is not taken over, and nothing in the answer may run."""
    response, session = await _get(hass, _add_entry(hass), _Response())
    assert (response.body, response.content_type) == (_PNG, "image/png")
    assert response.headers["Content-Security-Policy"] == "default-src 'none'; sandbox"
    kwargs = session.get.call_args.kwargs
    assert kwargs["allow_redirects"] is False
    assert kwargs["timeout"].total == 10


@pytest.mark.parametrize(
    "answer",
    [
        pytest.param(_Response(body=b"<html></html>"), id="no picture"),
        pytest.param(_Response(body=_PNG + b"x" * 1024 * 1024), id="too large"),
        pytest.param(_Response(status=302), id="redirect"),
        pytest.param(TimeoutError(), id="timeout"),
    ],
)
async def test_anything_else_is_not_found(hass: HomeAssistant, answer: Any) -> None:
    """Only a picture of acceptable size is passed on."""
    with pytest.raises(web.HTTPNotFound):
        await _get(hass, _add_entry(hass), answer)


async def test_entry_of_another_integration(hass: HomeAssistant) -> None:
    """The view serves the entries of this integration only."""
    with pytest.raises(web.HTTPNotFound):
        await _get(hass, _add_entry(hass, domain="other"), _Response())
