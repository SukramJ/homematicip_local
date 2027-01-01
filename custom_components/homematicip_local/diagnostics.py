"""Diagnostics support for Homematic(IP) Local for OpenCCU."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Iterable
from dataclasses import asdict
import re
from typing import Any, Final, cast

from aiohomematic.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.components.diagnostics import REDACTED, async_redact_data
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

from . import HomematicConfigEntry
from .const import CONF_CALLBACK_HOST, CONF_LOOM_BOX_TOKEN, CONF_LOOM_INSTANCE_ID, CONF_LOOM_TOKEN, LEGACY_LOOM_BOX_KEYS
from .control_unit import ControlUnit
from .support import async_get_feature_overview

# The loom backend carries its own secrets next to the CCU credentials: the
# daemon bearer token, the openccu-lite box token, and the box web account an
# entry from an earlier release may still hold until it pairs again.
# The other keys identify the installation: the unique_id is the CCU serial, and
# discovery_keys hold what the CCU or the daemon announced.
REDACT_CONFIG = {
    CONF_USERNAME,
    CONF_PASSWORD,
    CONF_LOOM_TOKEN,
    CONF_LOOM_BOX_TOKEN,
    *LEGACY_LOOM_BOX_KEYS,
    CONF_CALLBACK_HOST,
    CONF_HOST,
    CONF_LOOM_INSTANCE_ID,
    "discovery_keys",
    "unique_id",
}
_REDACT_SYSTEM_INFORMATION: Final = {"serial", "hostname"}
# Placeholders of a diagnosis that name the CCU, a host or a device.
_REDACT_PLACEHOLDERS: Final = {"address", "advertised_host", "central", "host"}

# Same shape the routing-key scoping in `__init__.py` recognises: ``CUX`` plus a
# two-digit device type plus a five-digit running number, so ``CUX2801001``.
# Matched against the device address here rather than a unique_id, so it is
# anchored and not surrounded by key separators.
_CUXD_ADDRESS = re.compile(r"^CUX\d{7}", re.IGNORECASE)

# The diagnostics download waits for the reports, so their number and the
# time per report are bounded.
_MAX_REPORTS: Final = 5
_REPORT_TIMEOUT: Final = 10.0


def _identifier_pattern(*, hosts: Iterable[str], identifiers: Iterable[str]) -> re.Pattern[str] | None:
    """
    Return the pattern that finds the identifiers of this installation in a text, or None without any.

    A host name without a dot or colon may be an ordinary word ("ccu"), so it is
    only looked for where a URL names its host.
    """
    parts = {re.escape(identifier) for identifier in identifiers if identifier}
    for host in filter(None, hosts):
        parts.add(re.escape(host) if "." in host or ":" in host else f"(?<=//){re.escape(host)}")
    if not parts:
        return None
    # The longest first: a serial may start with a shorter identifier.
    alternatives = "|".join(sorted(parts, key=len, reverse=True))
    return re.compile(rf"(?<![A-Za-z0-9])(?:{alternatives})(?![A-Za-z0-9])", re.IGNORECASE)


def _mask(*, value: Any, pattern: re.Pattern[str], masks: dict[str, str]) -> Any:
    """
    Return the diagnostics with every identifier replaced, in keys as well as in texts.

    One identifier always gets the same replacement, so that a reader still
    sees which lines belong to one device.
    """
    if isinstance(value, str):
        return pattern.sub(
            lambda match: masks.setdefault(match.group().upper(), f"**identifier {len(masks) + 1}**"), value
        )
    if isinstance(value, dict):
        return {
            _mask(value=key, pattern=pattern, masks=masks): _mask(value=item, pattern=pattern, masks=masks)
            for key, item in value.items()
        }
    if isinstance(value, tuple):
        return tuple(_mask(value=item, pattern=pattern, masks=masks) for item in value)
    if isinstance(value, list):
        return [_mask(value=item, pattern=pattern, masks=masks) for item in value]
    return value


async def _public_reports(*, get_report: Callable[..., Awaitable[Any]], report_ids: list[str]) -> list[dict[str, Any]]:
    """
    Return the public variant of the first reports, or why one is missing.

    Bounded in count and time, because the download waits for it: a report
    that cannot be read is listed with its error instead of failing the
    download. The public variant replaces every identifier by a salted token
    and carries no salt, so the download may be attached to a public issue.
    """
    reports: list[dict[str, Any]] = []
    for report_id in list(dict.fromkeys(report_ids))[:_MAX_REPORTS]:
        try:
            async with asyncio.timeout(_REPORT_TIMEOUT):
                report = await get_report(report_id=report_id)
        except Exception as err:  # noqa: BLE001 - a missing report must not fail the download
            reports.append({"report_id": report_id, "error": f"{type(err).__name__}: {err}"})
            continue
        reports.append(report.model_dump(mode="json", by_alias=True, exclude_none=True))
    return reports


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: HomematicConfigEntry) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    diag: dict[str, Any] = {"config": async_redact_data(entry.as_dict(), REDACT_CONFIG)}
    if entry.state is not ConfigEntryState.LOADED:
        # Nothing to ask, and why it is so is what an issue about it needs.
        diag["entry_state"] = {"state": entry.state.value, "reason": entry.reason}
        return diag
    control_unit: ControlUnit = entry.runtime_data
    central = control_unit.central

    # The openccu-loom compat adapter exposes neither a device registry nor an
    # in-process metrics aggregator (metrics live in the daemon), so both are
    # optional here: models fall back to the device-derived set, metrics are
    # omitted.
    if (device_registry := getattr(central, "device_registry", None)) is not None:
        diag["models"] = device_registry.models
    else:
        diag["models"] = tuple(sorted({device.model for device in central.device_coordinator.devices}))
    diag["system_information"] = async_redact_data(asdict(central.system_information), _REDACT_SYSTEM_INFORMATION)
    diag["system_health"] = central.health.to_dict()
    # What the backend offers and how each value arrives. The catalog document itself
    # is left out: it is the static content of the pinned openccu-data release.
    feature_overview = await async_get_feature_overview(hass=hass, central=central)
    feature_overview.pop("catalog", None)
    diag["feature_overview"] = feature_overview
    if (metrics_aggregator := getattr(central, "metrics_aggregator", None)) is not None:
        diag["metrics"] = metrics_aggregator.snapshot().to_dict()
    diag["incident_store"] = await central.cache_coordinator.incident_store.get_diagnostics()
    # The open diagnoses (openccu-loom ADR 0098) in their wire form, the same
    # set the diagnosis Repairs are reconciled against; empty on a backend that
    # publishes none.
    open_diagnoses = [diagnosis for _, diagnosis in sorted(control_unit.open_diagnoses.items())]
    diag["diagnoses"] = [diagnosis.to_wire() for diagnosis in open_diagnoses]
    for diagnosis in diag["diagnoses"]:
        # The central carries the name the user gave the CCU.
        if central_name := diagnosis["scope"]["central"]:
            diagnosis["scope"]["central"] = REDACTED
            diagnosis["key"] = diagnosis["key"].replace(central_name, REDACTED)
        diagnosis["placeholders"] = async_redact_data(diagnosis["placeholders"], _REDACT_PLACEHOLDERS)
    # The public report each diagnosis names; only a central that serves
    # reports has the accessor (the openccu-loom compat central).
    if (get_report := getattr(central, "get_public_diagnostic_report", None)) is not None:
        diag["diagnostic_reports"] = await _public_reports(
            get_report=get_report,
            report_ids=[diagnosis.report_id for diagnosis in open_diagnoses if diagnosis.report_id],
        )

    # Command throttle statistics per interface
    diag["command_throttle"] = {
        client.interface_id: {
            "interval": client.command_throttle.interval,
            "is_enabled": client.command_throttle.is_enabled,
            "queue_size": client.command_throttle.queue_size,
            "throttled_count": client.command_throttle.throttled_count,
            "critical_count": client.command_throttle.critical_count,
            "burst_count": client.command_throttle.burst_count,
            "burst_threshold": client.command_throttle.burst_threshold,
            "burst_window": client.command_throttle.burst_window,
        }
        for client in central.client_coordinator.clients
    }

    # Two questions an architecture review could not answer from any repository:
    # does anyone run a daemon fronting several CCUs, and do CUxD devices occur
    # in production. Each decides whether a known divergence is a correctness
    # problem or a footnote, and neither is measurable without telemetry — which
    # this integration does not have and should not grow. A diagnostics dump
    # answers both without reporting anything: the numbers reach a maintainer
    # only when a user chooses to attach their own dump to a bug report.
    #
    # `daemon_central_count` exists on the openccu-loom adapter only, and only
    # from the release that publishes it, so it is read defensively and omitted
    # rather than guessed — the same treatment as `device_registry` above.
    deployment: dict[str, Any] = {
        "backend": control_unit.config.backend,
        "cuxd_devices": sum(1 for device in central.device_coordinator.devices if _CUXD_ADDRESS.match(device.address)),
    }
    if (central_count := getattr(central, "daemon_central_count", None)) is not None:
        deployment["daemon_centrals"] = central_count
    diag["deployment"] = deployment

    pattern = _identifier_pattern(
        hosts=(entry.data.get(CONF_HOST, ""), entry.data.get(CONF_CALLBACK_HOST) or ""),
        identifiers=(
            entry.unique_id or "",
            getattr(central.system_information, "serial", None) or "",
            *(device.address for device in central.device_coordinator.devices),
            *(diagnosis.scope.device or "" for diagnosis in open_diagnoses),
        ),
    )
    return diag if pattern is None else cast("dict[str, Any]", _mask(value=diag, pattern=pattern, masks={}))
