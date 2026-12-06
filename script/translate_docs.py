#!/usr/bin/env python3
"""
Track the German translations of the documentation site.

Every English page ``docs/<path>.md`` is paired with ``docs/<path>.de.md``. The German
page carries the hash of the English source it was translated from in its front matter
(``translation_source_hash``, the first 12 hex digits of the SHA-256 of the English
file's bytes). A page whose stored hash differs from the current English file is
outdated. Pages listed under ``exclude_docs`` in ``mkdocs.yml`` are not part of the site
and are skipped.

Translation itself is done by hand; terminology rules are in docs/glossary_terms.yml.
This script only reports the status, scaffolds missing German pages and records the
source hash once a translation is up to date.

Usage:
  python3 script/translate_docs.py                       # status of all pages
  python3 script/translate_docs.py --check               # exit 1 if any page is not current
  python3 script/translate_docs.py --scaffold            # create placeholders for missing pages
  python3 script/translate_docs.py --mark-current docs/faq.de.md

Exit codes:
  0: Everything OK (or status only)
  1: Pages are outdated, missing or scaffolds (--check), or --mark-current failed
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import datetime as dt
from enum import StrEnum
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
MKDOCS_FILE = ROOT / "mkdocs.yml"

DE_SUFFIX = ".de.md"
SCAFFOLD_MARKER = "Diese Seite ist noch nicht übersetzt"

SCAFFOLD_CONTENT = """<!-- This page needs a German translation.

Source: docs/{rel_path}

1. Translate docs/{rel_path} into this file, following docs/glossary_terms.yml.
2. Run: python3 script/translate_docs.py --mark-current docs/{de_rel_path}
-->

!!! warning "{marker}"

    Diese Seite ist noch nicht auf Deutsch verfügbar.
    Bitte die [englische Version]({en_name}) nutzen.
"""


class Status(StrEnum):
    """Translation status of an English page."""

    CURRENT = "current"
    OUTDATED = "outdated"
    MISSING = "missing"
    SCAFFOLD = "scaffold"


@dataclass(frozen=True, slots=True)
class PageStatus:
    """Status of one English page and its German counterpart."""

    en_path: Path
    status: Status


def compute_hash(*, path: Path) -> str:
    """Return the first 12 hex digits of the SHA-256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def de_path_for(*, en_path: Path) -> Path:
    """Return the German page for an English page."""
    return en_path.with_name(en_path.name.removesuffix(".md") + DE_SUFFIX)


def en_path_for(*, de_path: Path) -> Path:
    """Return the English page for a German page."""
    return de_path.with_name(de_path.name.removesuffix(DE_SUFFIX) + ".md")


def parse_front_matter(*, content: str) -> dict[str, str]:
    """Return the ``key: value`` pairs of a page's front matter."""
    if not content.startswith("---\n"):
        return {}
    end = content.find("\n---\n", 4)
    if end == -1:
        return {}
    metadata: dict[str, str] = {}
    for line in content[4:end].splitlines():
        key, sep, value = line.partition(": ")
        if sep:
            metadata[key.strip()] = value.strip()
    return metadata


def read_exclude_docs(*, mkdocs_file: Path) -> list[str]:
    """
    Return the entries of the ``exclude_docs`` block in mkdocs.yml.

    Only literal paths and directory prefixes (ending in ``/``) are supported; a glob or
    negation pattern raises ``ValueError`` instead of being matched approximately.
    """
    entries: list[str] = []
    in_block = False
    for line in mkdocs_file.read_text(encoding="utf-8").splitlines():
        if not in_block:
            if line.strip() == "exclude_docs: |":
                in_block = True
            continue
        if line and not line.startswith(" "):
            break
        if entry := line.strip():
            if any(char in entry for char in "*?[!"):
                raise ValueError(f"Unsupported exclude_docs pattern in {mkdocs_file.name}: {entry}")
            entries.append(entry)
    return entries


def is_excluded(*, rel_path: str, excludes: list[str]) -> bool:
    """Return whether a docs-relative path matches an ``exclude_docs`` entry."""
    return any(
        rel_path.startswith(entry) if entry.endswith("/") else rel_path == entry.lstrip("/") for entry in excludes
    )


def source_pages(*, docs_dir: Path, excludes: list[str]) -> list[Path]:
    """Return all English pages of the site, sorted by path."""
    return sorted(
        path
        for path in docs_dir.rglob("*.md")
        if not path.name.endswith(DE_SUFFIX)
        and not is_excluded(rel_path=path.relative_to(docs_dir).as_posix(), excludes=excludes)
    )


def page_status(*, en_path: Path) -> Status:
    """Return the translation status of an English page."""
    de_path = de_path_for(en_path=en_path)
    if not de_path.exists():
        return Status.MISSING
    de_content = de_path.read_text(encoding="utf-8")
    if SCAFFOLD_MARKER in de_content:
        return Status.SCAFFOLD
    stored_hash = parse_front_matter(content=de_content).get("translation_source_hash")
    return Status.CURRENT if stored_hash == compute_hash(path=en_path) else Status.OUTDATED


def collect_status(*, docs_dir: Path, mkdocs_file: Path) -> list[PageStatus]:
    """Return the status of every English page of the site."""
    excludes = read_exclude_docs(mkdocs_file=mkdocs_file)
    return [
        PageStatus(en_path=en_path, status=page_status(en_path=en_path))
        for en_path in source_pages(docs_dir=docs_dir, excludes=excludes)
    ]


def cmd_status(*, docs_dir: Path, mkdocs_file: Path) -> int:
    """Print the status of every page."""
    pages = collect_status(docs_dir=docs_dir, mkdocs_file=mkdocs_file)
    icons = {Status.CURRENT: "+", Status.OUTDATED: "~", Status.MISSING: "-", Status.SCAFFOLD: "?"}
    for page in pages:
        print(f"  [{icons[page.status]}] {page.en_path.relative_to(docs_dir).as_posix()}")
    print(f"\nTotal: {len(pages)} pages")
    for status in Status:
        print(f"  [{icons[status]}] {status.value:<9} {sum(1 for page in pages if page.status is status)}")
    return 0


def cmd_check(*, docs_dir: Path, mkdocs_file: Path) -> int:
    """Report pages that are not current; return 1 if there are any."""
    issues = [
        page for page in collect_status(docs_dir=docs_dir, mkdocs_file=mkdocs_file) if page.status is not Status.CURRENT
    ]
    if not issues:
        print("All translations are up to date.")
        return 0
    print(f"Found {len(issues)} translation issue(s):\n")
    for page in issues:
        print(f"  {page.status.value.upper():<9} {page.en_path.relative_to(docs_dir).as_posix()}")
    print("\nTranslate the page, then run: python3 script/translate_docs.py --mark-current docs/<page>.de.md")
    return 1


def cmd_scaffold(*, docs_dir: Path, mkdocs_file: Path) -> int:
    """Create placeholder German pages for every missing translation."""
    created = 0
    for page in collect_status(docs_dir=docs_dir, mkdocs_file=mkdocs_file):
        if page.status is not Status.MISSING:
            continue
        de_path = de_path_for(en_path=page.en_path)
        de_path.write_text(
            SCAFFOLD_CONTENT.format(
                rel_path=page.en_path.relative_to(docs_dir).as_posix(),
                de_rel_path=de_path.relative_to(docs_dir).as_posix(),
                marker=SCAFFOLD_MARKER,
                en_name=page.en_path.name,
            ),
            encoding="utf-8",
        )
        print(f"  Created scaffold: docs/{de_path.relative_to(docs_dir).as_posix()}")
        created += 1
    print(f"\n{created} scaffold(s) created.")
    return 0


def mark_current(*, de_path: Path, docs_dir: Path, today: dt.date) -> str:
    """
    Record the current hash of the English source in a German page's front matter.

    The three ``translation_*`` keys are written first; other front matter keys are kept
    after them.

    Returns:
        The recorded source hash.
    """
    if not de_path.name.endswith(DE_SUFFIX):
        raise ValueError(f"{de_path} is not a {DE_SUFFIX} file")
    if not de_path.exists():
        raise FileNotFoundError(f"{de_path} does not exist")
    en_path = en_path_for(de_path=de_path)
    if not en_path.exists():
        raise FileNotFoundError(f"Source {en_path} does not exist")
    source_hash = compute_hash(path=en_path)
    content = de_path.read_text(encoding="utf-8")
    metadata = {
        "translation_source": f"docs/{en_path.relative_to(docs_dir).as_posix()}",
        "translation_date": today.isoformat(),
        "translation_source_hash": source_hash,
    }
    for key, value in parse_front_matter(content=content).items():
        metadata.setdefault(key, value)
    end = content.find("\n---\n", 4) if content.startswith("---\n") else -1
    body = content[end + 5 :] if end != -1 else "\n" + content
    header = "---\n" + "".join(f"{key}: {value}\n" for key, value in metadata.items()) + "---\n"
    de_path.write_text(header + body, encoding="utf-8")
    return source_hash


def cmd_mark_current(*, files: list[str], docs_dir: Path) -> int:
    """Mark the given German pages as current; return 1 if any failed."""
    if not files:
        print("ERROR: Specify the German page(s) to mark as current.")
        return 1
    failed = 0
    today = dt.datetime.now(tz=dt.UTC).date()
    for file in files:
        de_path = (ROOT / file).resolve() if not Path(file).is_absolute() else Path(file)
        try:
            source_hash = mark_current(de_path=de_path, docs_dir=docs_dir, today=today)
        except (ValueError, FileNotFoundError) as err:
            print(f"  ERROR: {err}")
            failed += 1
            continue
        print(f"  Marked current: docs/{de_path.relative_to(docs_dir).as_posix()} (hash: {source_hash})")
    return 1 if failed else 0


def main(*, argv: list[str] | None = None) -> int:
    """Parse the arguments and run the selected command."""
    parser = argparse.ArgumentParser(description="Track the German translations of the docs site.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="exit 1 if any page is not current")
    group.add_argument("--scaffold", action="store_true", help="create placeholders for missing pages")
    group.add_argument("--mark-current", action="store_true", help="record the current source hash in the given pages")
    parser.add_argument("files", nargs="*", help="German pages for --mark-current")
    args = parser.parse_args(argv)

    if args.mark_current:
        return cmd_mark_current(files=args.files, docs_dir=DOCS_DIR)
    if args.files:
        parser.error("files are only accepted with --mark-current")
    if args.check:
        return cmd_check(docs_dir=DOCS_DIR, mkdocs_file=MKDOCS_FILE)
    if args.scaffold:
        return cmd_scaffold(docs_dir=DOCS_DIR, mkdocs_file=MKDOCS_FILE)
    return cmd_status(docs_dir=DOCS_DIR, mkdocs_file=MKDOCS_FILE)


if __name__ == "__main__":
    sys.exit(main())
