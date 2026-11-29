"""Fixtures for the browser leg of the editor acceptance.

The backend stack (godevccu + Mosquitto + daemon) is the one the WebSocket leg
uses (``tests/e2e/stack.py``); on top of it runs a real Home Assistant process
with one loom entry, which the browser opens.
"""

from __future__ import annotations

from collections.abc import Iterator
import importlib.util
import os
from pathlib import Path
import tempfile
from typing import Any

import pytest
import pytest_socket

from custom_components.homematicip_local.const import (
    CONF_ADVANCED_CONFIG,
    CONF_BACKEND,
    CONF_INSTANCE_NAME,
    CONF_LOOM_PORT,
    CONF_LOOM_TOKEN,
    CONF_TLS,
    CONF_VERIFY_TLS,
)
from homeassistant.const import CONF_HOST

from .hass_process import HassInstance, hass_process

from tests.e2e.stack import DAEMON_TOKEN, BackendStack, backend_stack, binaries_available

# The default test run (requirements_test.txt) has no Playwright; the module
# that imports it is collected only where requirements_e2e_browser.txt is
# installed, and skipped there unless selected with -m e2e_browser.
collect_ignore_glob = [] if importlib.util.find_spec("playwright") else ["test_*.py"]

# The serial godevccu reports; the relay resolves the entry's daemon central
# from the entry's unique_id (tests/e2e/test_loom_editor_relay.py SERIAL).
SERIAL = "DEVCCU0001"


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip the browser leg unless it is selected with ``-m e2e_browser``.

    It starts real processes and a browser and must never run as part of the
    default ``pytest tests`` (xdist) invocation.
    """
    if "e2e_browser" in (config.getoption("markexpr") or ""):
        return
    skip = pytest.mark.skip(reason="editor browser leg: run explicitly with -m e2e_browser -n0")
    for item in items:
        if "e2e_browser" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(autouse=True)
def verify_cleanup() -> Iterator[None]:
    """Replace the HA plugin's cleanup verifier.

    Home Assistant runs in its own process here; the test process holds only
    Playwright's driver threads, which the strict verifier would flag.
    """
    return


@pytest.fixture(autouse=True)
def _browser_enable_sockets() -> None:
    """Re-enable loopback sockets the HA test plugin blocks per test."""
    pytest_socket.enable_socket()
    pytest_socket.socket_allow_hosts(["127.0.0.1", "::1", "localhost"], allow_unix_socket=True)


@pytest.fixture(scope="session")
def workdir() -> Iterator[Path]:
    """Hold every process log; ``E2E_BROWSER_WORKDIR`` keeps them for CI artefacts."""
    if keep := os.environ.get("E2E_BROWSER_WORKDIR"):
        path = Path(keep)
        path.mkdir(parents=True, exist_ok=True)
        yield path
        return
    with tempfile.TemporaryDirectory(prefix="hmip-e2e-browser-") as td:
        yield Path(td)


@pytest.fixture(scope="session")
def backend(workdir: Path) -> Iterator[BackendStack]:
    """Bring up godevccu + Mosquitto + daemon once."""
    ok, reason = binaries_available()
    if not ok:
        pytest.skip(f"e2e backend binaries unavailable: {reason}")
    pytest_socket.enable_socket()
    pytest_socket.socket_allow_hosts(["127.0.0.1", "::1", "localhost"], allow_unix_socket=True)
    stack_dir = workdir / "stack"
    stack_dir.mkdir(exist_ok=True)
    with backend_stack(stack_dir) as stack:
        yield stack


@pytest.fixture(scope="session")
def hass_instance(workdir: Path, backend: BackendStack) -> Iterator[HassInstance]:
    """Run Home Assistant with one loom entry against the shared daemon."""
    # The entry data the WebSocket leg's MockConfigEntry carries
    # (tests/e2e/test_loom_editor_relay.py), as stored config-entry data.
    entry_data: dict[str, Any] = {
        CONF_BACKEND: "loom",
        CONF_INSTANCE_NAME: "E2eBrowser",
        CONF_HOST: "127.0.0.1",
        CONF_LOOM_PORT: backend.daemon_rest_port,
        CONF_LOOM_TOKEN: DAEMON_TOKEN,
        CONF_TLS: False,
        CONF_VERIFY_TLS: False,
        CONF_ADVANCED_CONFIG: {},
    }
    with hass_process(workdir, entry_data=entry_data, unique_id=SERIAL, title="E2eBrowser") as hass:
        yield hass
