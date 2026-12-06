"""Tests for script/translate_docs.py."""

from __future__ import annotations

import datetime as dt
import importlib.util
from pathlib import Path
import sys
from types import ModuleType

import pytest

_SCRIPT = Path(__file__).resolve().parents[1] / "script" / "translate_docs.py"


def _load_script() -> ModuleType:
    """Load the script as a module."""
    spec = importlib.util.spec_from_file_location("translate_docs", _SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


td = _load_script()

_MKDOCS = """site_name: Test
exclude_docs: |
  internal.md
  includes/

theme:
  name: material
"""


@pytest.fixture
def site(tmp_path: Path) -> tuple[Path, Path]:
    """Return a docs dir and an mkdocs.yml with an exclude_docs block."""
    docs_dir = tmp_path / "docs"
    (docs_dir / "includes").mkdir(parents=True)
    mkdocs_file = tmp_path / "mkdocs.yml"
    mkdocs_file.write_text(_MKDOCS, encoding="utf-8")
    return docs_dir, mkdocs_file


def _translate(*, docs_dir: Path, name: str, source_hash: str | None) -> Path:
    """Write a German page, optionally with a source hash."""
    de_path = docs_dir / name
    header = f"---\ntranslation_source: docs/x.md\ntranslation_source_hash: {source_hash}\n---\n" if source_hash else ""
    de_path.write_text(header + "\n# Seite\n", encoding="utf-8")
    return de_path


def test_read_exclude_docs_stops_at_next_key(site: tuple[Path, Path]) -> None:
    """Return the block entries only, not the following keys."""
    _, mkdocs_file = site
    assert td.read_exclude_docs(mkdocs_file=mkdocs_file) == ["internal.md", "includes/"]


def test_read_exclude_docs_refuses_glob(tmp_path: Path) -> None:
    """Raise on a glob pattern instead of matching it approximately."""
    mkdocs_file = tmp_path / "mkdocs.yml"
    mkdocs_file.write_text("exclude_docs: |\n  drafts/*.md\n", encoding="utf-8")
    with pytest.raises(ValueError, match="drafts/\\*.md"):
        td.read_exclude_docs(mkdocs_file=mkdocs_file)


def test_collect_status(site: tuple[Path, Path]) -> None:
    """Classify each page and skip excluded ones."""
    docs_dir, mkdocs_file = site
    for name in ("current.md", "outdated.md", "missing.md", "scaffold.md", "internal.md", "includes/abbr.md"):
        (docs_dir / name).write_text(f"# {name}\n", encoding="utf-8")
    _translate(docs_dir=docs_dir, name="current.de.md", source_hash=td.compute_hash(path=docs_dir / "current.md"))
    _translate(docs_dir=docs_dir, name="outdated.de.md", source_hash="000000000000")
    (docs_dir / "scaffold.de.md").write_text(f'!!! warning "{td.SCAFFOLD_MARKER}"\n', encoding="utf-8")

    result = {page.en_path.name: page.status for page in td.collect_status(docs_dir=docs_dir, mkdocs_file=mkdocs_file)}

    assert result == {
        "current.md": td.Status.CURRENT,
        "missing.md": td.Status.MISSING,
        "outdated.md": td.Status.OUTDATED,
        "scaffold.md": td.Status.SCAFFOLD,
    }


def test_page_without_hash_is_outdated(site: tuple[Path, Path]) -> None:
    """Treat a German page without front matter as outdated."""
    docs_dir, _ = site
    (docs_dir / "page.md").write_text("# Page\n", encoding="utf-8")
    _translate(docs_dir=docs_dir, name="page.de.md", source_hash=None)
    assert td.page_status(en_path=docs_dir / "page.md") is td.Status.OUTDATED


def test_cmd_check_exit_codes(site: tuple[Path, Path], capsys: pytest.CaptureFixture[str]) -> None:
    """Return 1 while a page is not current, 0 once it is."""
    docs_dir, mkdocs_file = site
    (docs_dir / "page.md").write_text("# Page\n", encoding="utf-8")
    assert td.cmd_check(docs_dir=docs_dir, mkdocs_file=mkdocs_file) == 1
    assert "MISSING   page.md" in capsys.readouterr().out

    _translate(docs_dir=docs_dir, name="page.de.md", source_hash=td.compute_hash(path=docs_dir / "page.md"))
    assert td.cmd_check(docs_dir=docs_dir, mkdocs_file=mkdocs_file) == 0


def test_mark_current_adds_header(site: tuple[Path, Path]) -> None:
    """Add the front matter to a German page that has none."""
    docs_dir, _ = site
    (docs_dir / "sub").mkdir()
    (docs_dir / "sub" / "page.md").write_text("# Page\n", encoding="utf-8")
    de_path = docs_dir / "sub" / "page.de.md"
    de_path.write_text("# Seite\n", encoding="utf-8")

    source_hash = td.mark_current(de_path=de_path, docs_dir=docs_dir, today=dt.date(2026, 12, 6))

    assert de_path.read_text(encoding="utf-8") == (
        "---\ntranslation_source: docs/sub/page.md\ntranslation_date: 2026-12-06\n"
        f"translation_source_hash: {source_hash}\n---\n\n# Seite\n"
    )
    assert td.page_status(en_path=docs_dir / "sub" / "page.md") is td.Status.CURRENT


def test_mark_current_replaces_hash_and_keeps_other_keys(site: tuple[Path, Path]) -> None:
    """Replace the translation keys and keep any other front matter key."""
    docs_dir, _ = site
    (docs_dir / "page.md").write_text("# Page\n", encoding="utf-8")
    de_path = docs_dir / "page.de.md"
    de_path.write_text(
        "---\ntranslation_source_hash: 000000000000\nsearch: exclude\n---\n\n# Seite\n---\nText\n",
        encoding="utf-8",
    )

    source_hash = td.mark_current(de_path=de_path, docs_dir=docs_dir, today=dt.date(2026, 12, 6))

    content = de_path.read_text(encoding="utf-8")
    assert td.parse_front_matter(content=content) == {
        "translation_source": "docs/page.md",
        "translation_date": "2026-12-06",
        "translation_source_hash": source_hash,
        "search": "exclude",
    }
    assert content.endswith("---\n\n# Seite\n---\nText\n")


@pytest.mark.parametrize(
    ("name", "error"),
    [("page.md", ValueError), ("absent.de.md", FileNotFoundError), ("orphan.de.md", FileNotFoundError)],
)
def test_mark_current_rejects(site: tuple[Path, Path], name: str, error: type[Exception]) -> None:
    """Refuse a non-German page, a missing page and a page without source."""
    docs_dir, _ = site
    (docs_dir / "page.md").write_text("# Page\n", encoding="utf-8")
    (docs_dir / "orphan.de.md").write_text("# Waise\n", encoding="utf-8")
    with pytest.raises(error):
        td.mark_current(de_path=docs_dir / name, docs_dir=docs_dir, today=dt.date(2026, 12, 6))


def test_cmd_scaffold_creates_placeholder(site: tuple[Path, Path]) -> None:
    """Create a scaffold for a missing page that counts as scaffold afterwards."""
    docs_dir, mkdocs_file = site
    (docs_dir / "page.md").write_text("# Page\n", encoding="utf-8")
    assert td.cmd_scaffold(docs_dir=docs_dir, mkdocs_file=mkdocs_file) == 0
    assert "--mark-current docs/page.de.md" in (docs_dir / "page.de.md").read_text(encoding="utf-8")
    assert td.page_status(en_path=docs_dir / "page.md") is td.Status.SCAFFOLD
