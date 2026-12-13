from __future__ import annotations

from pathlib import Path

import ufoLib2

from octalfont.config import load_config
from octalfont.glyphs import GlyphSets
from octalfont.sources.notdef import ensure_notdef
from octalfont.ui import PlainReporter, create_reporter

YAML = """family: Demo Font
version: "1.000"
copyright_year: 2025
repository: https://github.com/Example/demo
vendor_id: DEMO
designer: Someone
spacing: {mode: proportional}
notdef: {advance: 500, side_margin: 0.2}
"""


def test_notdef_shape_comes_from_font_yaml(tmp_path: Path):
    (tmp_path / "sources").mkdir()
    (tmp_path / "sources/font.yaml").write_text(YAML, encoding="utf-8")
    ufo = ufoLib2.Font()

    ensure_notdef(ufo, load_config(tmp_path))

    glyph = ufo[".notdef"]
    assert glyph.width == 500
    assert glyph.getBounds(ufo.layers.defaultLayer)[0] == 100


def test_project_glyph_sets_do_not_leak_between_projects(tmp_path: Path):
    (tmp_path / "GF_Latin_Core.nam").write_text("0x0041\n", encoding="utf-8")

    assert GlyphSets(tmp_path).unicodes("GF_Latin_Core") == [0x41]
    assert len(GlyphSets().unicodes("GF_Latin_Core")) > 1


def test_ci_gets_plain_output(monkeypatch):
    monkeypatch.setattr("sys.stdout.isatty", lambda: True)
    monkeypatch.setenv("CI", "true")

    assert isinstance(create_reporter(), PlainReporter)
