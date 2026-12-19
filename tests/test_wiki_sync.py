"""Tests for the script that mirrors ``docs/`` into the GitHub Wiki."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "wiki_sync.py"
REPO = "octalmesh/octalfont"


@pytest.fixture(scope="module")
def wiki_sync():
    """Load the script as a module."""
    spec = importlib.util.spec_from_file_location("wiki_sync", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    ("path", "name"),
    [
        ("README.md", "Home"),
        ("CODE_OF_CONDUCT.md", "Code-Of-Conduct"),
        ("technical/build.md", "Technical-Build"),
        ("design/README.md", "Design"),
        ("design/sketches/README.md", "Design-Sketches"),
        ("uk/SUPPORT.md", "Uk-Support"),
    ],
)
def test_page_name(wiki_sync, path, name):
    """Paths are flattened into wiki page names."""
    assert wiki_sync.page_name(Path(path)) == name


def build(tmp_path: Path) -> Path:
    """Create a small repository and return the wiki directory."""
    (tmp_path / "docs" / "technical").mkdir(parents=True)
    (tmp_path / "assets").mkdir()
    (tmp_path / "docs" / "README.md").write_text(
        "[Build](technical/build.md#install) [Root](../README.md) ![Logo](../assets/logo.svg)\n"
        '<a href="CONTRIBUTING.md">c</a> [Site](https://octalmesh.com) [Jump](#top) [Folder](../assets)\n',
        encoding="utf-8",
    )
    (tmp_path / "docs" / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")
    (tmp_path / "docs" / "technical" / "build.md").write_text("[Back](../README.md)\n", encoding="utf-8")
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "Stale.md").write_text("old", encoding="utf-8")
    return wiki


def test_sync_rewrites_links(wiki_sync, tmp_path):
    """Links to docs become wiki pages, everything else becomes an absolute URL."""
    wiki = build(tmp_path)
    wiki_sync.sync(tmp_path, wiki, REPO, "release")
    home = (wiki / "Home.md").read_text(encoding="utf-8")

    assert "(Technical-Build#install)" in home
    assert f"(https://github.com/{REPO}/blob/release/README.md)" in home
    assert f"(https://raw.githubusercontent.com/{REPO}/release/assets/logo.svg)" in home
    assert 'href="Contributing"' in home
    assert "(https://octalmesh.com)" in home
    assert "(#top)" in home
    assert f"(https://github.com/{REPO}/tree/release/assets)" in home
    assert "Generated from [`docs/README.md`]" in home


def test_sync_replaces_old_pages(wiki_sync, tmp_path):
    """Stale pages disappear and the sidebar and footer are written."""
    wiki = build(tmp_path)
    written = wiki_sync.sync(tmp_path, wiki, REPO, "release")

    assert not (wiki / "Stale.md").exists()
    assert written == ["Contributing", "Home", "Technical-Build"]
    assert "[Contributing](Contributing)" in (wiki / "_Sidebar.md").read_text(encoding="utf-8")
    assert "generated" in (wiki / "_Footer.md").read_text(encoding="utf-8")
