#!/usr/bin/env python3
"""
Generate the diagnosis Repairs texts from the pinned openccu-data catalogue.

Home Assistant renders a Repairs issue from its ``translation_key`` and the
translation files only; the text cannot travel in placeholders without
rendering in the server's language. So every code of the openccu-data
diagnosis catalogue (openccu-loom ADR 0098) gets one ``issues`` entry,
``diagnosis_<code>``, in ``strings.json`` and ``translations/en.json`` (English)
and ``translations/de.json`` (German), plus ``diagnosis_unknown`` for a code
the pinned catalogue does not know. The title is the code's summary, the
description the summary followed by its steps.

The catalogue read is the installed openccu-data, which has to be the release
``manifest.json`` pins; any other version is refused, so the files always
describe the catalogue the integration ships with.

Usage:
    python3 script/generate_diagnosis_strings.py          # write the files
    python3 script/generate_diagnosis_strings.py --check  # exit 1 when they differ

The check compares content, not layout, which check_translations.py owns.
Every other ``issues`` entry is left as it is; an entry ``diagnosis_*`` that
the catalogue no longer has is removed.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from importlib.metadata import version
import json
from pathlib import Path
import sys
from typing import Any, Final

from openccu_data.diagnosis_catalog import DiagnosisCatalog, Text, diagnosis_catalog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_translations import dumps_sorted, sort_json

COMPONENT: Final = Path("custom_components/homematicip_local")
MANIFEST: Final = COMPONENT / "manifest.json"
PACKAGE: Final = "openccu-data"
KEY_PREFIX: Final = "diagnosis_"
UNKNOWN_KEY: Final = "diagnosis_unknown"

# File name relative to the component, and the catalogue language it carries.
FILES: Final[Mapping[str, str]] = {
    "strings.json": "en",
    "translations/en.json": "en",
    "translations/de.json": "de",
}
# check_translations.py keeps strings.json and de.json in its sorted form
# (dumps_sorted) and compares en.json with strings.json by content only, so
# en.json keeps the key order and two-space indent it has on disk.
_UNSORTED: Final = frozenset({"translations/en.json"})


def translation_key(*, code: str) -> str:
    """Return the key of a code; mirrors ``diagnosis_translation_key`` of the integration."""
    return f"{KEY_PREFIX}{code.replace('-', '_')}"


def pinned_version(*, manifest: Path = MANIFEST) -> str:
    """Return the openccu-data version ``manifest.json`` pins."""
    requirements = json.loads(manifest.read_text(encoding="utf-8"))["requirements"]
    for requirement in requirements:
        name, _, pin = requirement.partition("==")
        if name == PACKAGE:
            return pin
    msg = f"{manifest} pins no {PACKAGE}"
    raise ValueError(msg)


def _entry(*, summary: Text, steps: tuple[Text, ...], language: str) -> dict[str, str]:
    title = summary[language]
    description = title
    if steps:
        description += "\n\n" + "\n".join(f"{index}. {step[language]}" for index, step in enumerate(steps, start=1))
    return {"title": title, "description": description}


def generated_issues(*, catalog: DiagnosisCatalog, language: str) -> dict[str, dict[str, str]]:
    """Return the ``issues`` entries of one language."""
    issues = {
        translation_key(code=code): _entry(
            summary=entry.summary, steps=tuple(step.text for step in entry.steps), language=language
        )
        for code, entry in catalog.codes.items()
    }
    issues[UNKNOWN_KEY] = _entry(summary=catalog.fallback_summary, steps=(), language=language)
    return issues


def render(*, document: Mapping[str, Any], catalog: DiagnosisCatalog, language: str) -> dict[str, Any]:
    """Return the document with its diagnosis entries replaced by the generated ones."""
    result = dict(document)
    issues = {key: value for key, value in result.get("issues", {}).items() if not key.startswith(KEY_PREFIX)}
    generated = generated_issues(catalog=catalog, language=language)
    issues.update({key: generated[key] for key in sorted(generated)})
    result["issues"] = issues
    return result


def serialise(*, document: Mapping[str, Any], name: str) -> str:
    """Return the file content in the form the file keeps on disk."""
    if name in _UNSORTED:
        return json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    return dumps_sorted(document)


def outdated_files(*, component: Path = COMPONENT, catalog: DiagnosisCatalog | None = None) -> dict[Path, str]:
    """Return every file whose content differs from the generator's output, with that output."""
    catalog = catalog if catalog is not None else diagnosis_catalog()
    outdated: dict[Path, str] = {}
    for name, language in FILES.items():
        path = component / name
        current = json.loads(path.read_text(encoding="utf-8"))
        expected = render(document=current, catalog=catalog, language=language)
        if sort_json(current) != sort_json(expected):
            outdated[path] = serialise(document=expected, name=name)
    return outdated


def check_installed_version() -> str | None:
    """Return an error message when the installed openccu-data is not the pinned one."""
    installed, pinned = version(PACKAGE), pinned_version()
    if installed != pinned:
        return f"installed {PACKAGE} {installed} is not the pinned {pinned}; install the pinned release first"
    return None


def main() -> int:
    """Write the files, or with --check report the ones that differ."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--check", action="store_true", help="Do not write; exit 1 when a file differs")
    args = parser.parse_args()

    if (error := check_installed_version()) is not None:
        print(error, file=sys.stderr)
        return 2
    outdated = outdated_files()
    if args.check:
        for path in outdated:
            print(f"{path}: diagnosis issues differ from the catalogue; run script/generate_diagnosis_strings.py")
        return 1 if outdated else 0
    for path, content in outdated.items():
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
