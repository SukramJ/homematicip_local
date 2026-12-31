"""
Repairs issues from the backend-neutral diagnosis object (openccu-loom ADR 0098).

A central that publishes diagnoses (the openccu-loom backend) keeps its open set
as ``central.diagnoses`` — a mapping of ``key`` to
:class:`openccu_data.diagnosis.DiagnosisObject`. This module turns that set into
Home Assistant Repairs issues and keeps the two equal: every open diagnosis has
exactly one issue, and every diagnosis issue of the entry that is not in the
open set is deleted. It reconciles against the whole set, never against one
change, so a missed or reordered event cannot leave an issue behind.

The texts are not built here. ``script/generate_diagnosis_strings.py`` writes
one ``issues`` entry per code of the pinned openccu-data catalogue into
``strings.json`` and the translation files, so the frontend renders each issue
in the user's language from the ``translation_key`` alone. A code the pinned
catalogue does not know (a daemon newer than this integration) falls back to
the nearest known code in its ``parent`` chain, then to ``diagnosis_unknown``.

A backend without diagnoses (aiohomematic) reconciles against an empty set,
which deletes leftovers and creates nothing; the CCU-health issues of
``_on_system_status`` are not touched by this module.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import logging
from typing import TYPE_CHECKING, Final

from openccu_data.diagnosis_catalog import Diagnosis, DiagnosisCatalog

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN
from .support import plain_placeholders, plain_text

if TYPE_CHECKING:
    from openccu_data.diagnosis import DiagnosisObject

_LOGGER = logging.getLogger(__name__)

# Every diagnosis issue id and translation key carries this word, so the
# reconcile deletes only what it created and never a CCU-health issue.
DIAGNOSIS_ISSUE_TYPE: Final = "diagnosis"
DIAGNOSIS_UNKNOWN_KEY: Final = "diagnosis_unknown"
ACTION_REAUTH: Final = "reauth"

_SEVERITY: Final[Mapping[str, ir.IssueSeverity]] = {
    "warning": ir.IssueSeverity.WARNING,
    "error": ir.IssueSeverity.ERROR,
    "critical": ir.IssueSeverity.CRITICAL,
}


def diagnosis_translation_key(*, code: str) -> str:
    """
    Return the translation key of a catalogue code.

    Catalogue codes are lowercase slugs of ``[a-z0-9]`` parts joined by single
    hyphens (``_SLUG`` in ``openccu_data.diagnosis_catalog``), so replacing the
    hyphens by underscores is injective and yields a key of the shape every
    other issue of this integration has.
    """
    return f"{DIAGNOSIS_ISSUE_TYPE}_{code.replace('-', '_')}"


def diagnosis_issue_prefix(*, entry_id: str) -> str:
    """Return the prefix every diagnosis issue id of a config entry starts with."""
    return f"{entry_id}_{DIAGNOSIS_ISSUE_TYPE}_"


def diagnosis_issue_id(*, entry_id: str, diagnosis: DiagnosisObject) -> str:
    """
    Return the issue id of one open diagnosis: ``<entry>_diagnosis_<code>_<scope>``.

    The code is part of the id, so a diagnosis that changes its code on the
    same scope replaces its issue instead of keeping the old title.
    """
    scope = diagnosis.scope
    scope_part = "|".join(part for part in (scope.central, scope.interface_id, scope.device) if part)
    return f"{diagnosis_issue_prefix(entry_id=entry_id)}{diagnosis.code}_{scope_part}"


def resolve_catalog_entry(*, diagnosis: DiagnosisObject, catalog: DiagnosisCatalog) -> Diagnosis | None:
    """Return the catalogue entry of the code or of its nearest known ancestor, or None."""
    for code in (diagnosis.code, *diagnosis.parent):
        if (entry := catalog.get(code)) is not None:
            return entry
    return None


@dataclass(frozen=True, slots=True, kw_only=True)
class DiagnosisIssue:
    """One Repairs issue derived from an open diagnosis."""

    issue_id: str
    key: str
    translation_key: str
    severity: ir.IssueSeverity
    placeholders: Mapping[str, str]
    learn_more_url: str | None
    reauth: bool


def desired_issues(
    *, entry_id: str, open_set: Mapping[str, DiagnosisObject], catalog: DiagnosisCatalog
) -> dict[str, DiagnosisIssue]:
    """Return the issues the open set calls for, keyed by issue id."""
    issues: dict[str, DiagnosisIssue] = {}
    for diagnosis in open_set.values():
        if not diagnosis.is_open:
            continue
        entry = resolve_catalog_entry(diagnosis=diagnosis, catalog=catalog)
        placeholders = plain_placeholders(placeholders=diagnosis.placeholders)
        if entry is None:
            translation_key = DIAGNOSIS_UNKNOWN_KEY
            placeholders["code"] = plain_text(text=diagnosis.code)
        else:
            translation_key = diagnosis_translation_key(code=entry.code)
        issue_id = diagnosis_issue_id(entry_id=entry_id, diagnosis=diagnosis)
        issues[issue_id] = DiagnosisIssue(
            issue_id=issue_id,
            key=diagnosis.key,
            translation_key=translation_key,
            severity=_SEVERITY[diagnosis.severity],
            placeholders=placeholders,
            learn_more_url=entry.learn_more_url if entry is not None else None,
            reauth=entry is not None and entry.action == ACTION_REAUTH,
        )
    return issues


class DiagnosisRepairs:
    """Keeps a config entry's diagnosis Repairs equal to its central's open set."""

    def __init__(
        self,
        *,
        hass: HomeAssistant,
        entry_id: str,
        notifications_enabled: bool,
        catalog: DiagnosisCatalog,
    ) -> None:
        """
        Initialise for one config entry.

        The catalogue is passed in because loading it reads a file, which must
        not happen in the event loop this constructor runs in.
        """
        self._hass: Final = hass
        self._entry_id: Final = entry_id
        self._notifications_enabled: Final = notifications_enabled
        self._catalog: Final = catalog
        # The keys of open diagnoses that already started a reauth: one flow
        # per opening, not one per change of the set.
        self._reauth_started: set[str] = set()

    @callback
    def reconcile(self, *, open_set: Mapping[str, DiagnosisObject]) -> None:
        """Create the issues the open set calls for and delete every other diagnosis issue."""
        desired = desired_issues(entry_id=self._entry_id, open_set=open_set, catalog=self._catalog)
        self._start_reauth(desired=desired)
        if not self._notifications_enabled:
            desired = {}
        prefix = diagnosis_issue_prefix(entry_id=self._entry_id)
        for domain, issue_id in list(ir.async_get(self._hass).issues):
            if domain == DOMAIN and issue_id.startswith(prefix) and issue_id not in desired:
                ir.async_delete_issue(hass=self._hass, domain=DOMAIN, issue_id=issue_id)
        for issue in desired.values():
            ir.async_create_issue(
                hass=self._hass,
                domain=DOMAIN,
                issue_id=issue.issue_id,
                config_entry_id=self._entry_id,
                is_fixable=False,
                is_persistent=False,
                learn_more_url=issue.learn_more_url,
                severity=issue.severity,
                translation_key=issue.translation_key,
                translation_placeholders=dict(issue.placeholders),
            )

    def _start_reauth(self, *, desired: Mapping[str, DiagnosisIssue]) -> None:
        """Start reauthentication once for each newly opened diagnosis whose catalogue action asks for it."""
        open_reauth_keys = {issue.key for issue in desired.values() if issue.reauth}
        self._reauth_started &= open_reauth_keys
        if not (new_keys := open_reauth_keys - self._reauth_started):
            return
        self._reauth_started |= new_keys
        if (entry := self._hass.config_entries.async_get_entry(self._entry_id)) is None:
            return
        _LOGGER.warning(
            "Diagnosis %s asks for reauthentication; starting the reauthentication flow",
            ", ".join(sorted(new_keys)),
        )
        entry.async_start_reauth(self._hass)
