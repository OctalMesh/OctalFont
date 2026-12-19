"""Regression tests for the bugs found in the OctalFont review."""

from __future__ import annotations

from pathlib import Path

import pytest
import ufoLib2
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from conftest import TOOL_CONFIG
from octalfont import release as r
from octalfont.composites import CompositeConfig, MarkPlacer
from octalfont.errors import BuildError, OctalFontError, ToolError
from octalfont.publish import add_meta_to_all, find_built_fonts
from octalfont.release.version_file import VersionFile
from octalfont.sources.svg import draw_svg

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>'


def _tiny_font() -> TTFont:
    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder([".notdef"])
    builder.setupCharacterMap({})
    builder.setupGlyf({".notdef": TTGlyphPen(None).glyph()})
    builder.setupHorizontalMetrics({".notdef": (500, 0)})
    builder.setupHorizontalHeader(ascent=800, descent=-200)
    builder.setupNameTable({"familyName": "Demo", "styleName": "Regular"})
    builder.setupOS2()
    builder.setupPost()

    return builder.font


def test_meta_is_added_to_every_built_format(tmp_path: Path):
    pytest.importorskip("brotli")
    folders = {"ttf": "ttf", "otf": "otf", "webfonts": "woff2"}

    for folder, suffix in folders.items():
        (tmp_path / folder).mkdir()
        font = _tiny_font()
        font.flavor = "woff2" if suffix == "woff2" else None
        font.save(tmp_path / folder / f"Demo.{suffix}")

    (tmp_path / "ttf/notes.txt").write_text("not a font", encoding="utf-8")
    counts = add_meta_to_all(tmp_path, ["Latn", "Cyrl"])

    assert dict(counts) == {"TTF": 1, "OTF": 1, "WOFF2": 1}
    assert len(find_built_fonts(tmp_path)) == 3

    for path in find_built_fonts(tmp_path):
        with TTFont(path) as font:
            assert font["meta"].data == {"dlng": "Latn, Cyrl", "slng": "Latn, Cyrl"}


def test_no_fonts_means_empty_counter(tmp_path: Path):
    assert not add_meta_to_all(tmp_path, ["Latn"])


def test_error_exit_codes_are_distinct():
    assert OctalFontError.exit_code == 2
    assert ToolError.exit_code == 3
    assert BuildError.exit_code == 4


def _marks_font() -> ufoLib2.Font:
    font = ufoLib2.Font()

    for name, codepoint, box in [
        ("g", 0x67, (0, -250, 700, 560)),
        ("cedillacomb", 0x327, (-50, -200, 50, 0)),
    ]:
        glyph = font.newGlyph(name)
        glyph.unicodes = [codepoint]
        glyph.width = 0 if name.endswith("comb") else 850
        pen = glyph.getPen()
        x0, y0, x1, y1 = box

        pen.moveTo((x0, y0))
        pen.lineTo((x1, y0))
        pen.lineTo((x1, y1))
        pen.lineTo((x0, y1))
        pen.closePath()

    return font


def test_unicode_side_of_cedilla_is_below_unless_overridden():
    font = _marks_font()
    (below,) = MarkPlacer(font, CompositeConfig()).place("gcommaaccent", "g", [("cedillacomb", 0x327)])
    cfg = CompositeConfig(overrides={"gcommaaccent": {"cedillacomb": {"side": "above", "gap": 40}}})
    (above,) = MarkPlacer(font, cfg).place("gcommaaccent", "g", [("cedillacomb", 0x327)])

    assert below.side.value == "below" and below.dy < 0
    assert above.side.value == "above" and above.dy == 560 + 40 - (-200)


def _draw(tmp_path: Path, body: str, viewbox: str = "0 0 1000 1000"):
    path = tmp_path / "g.svg"
    path.write_text(SVG.format(vb=viewbox, body=body), encoding="utf-8")
    pen = BoundsPen(None)
    draw_svg(path, pen, Transform())

    return pen.bounds


def test_unfilled_and_hidden_shapes_are_not_glyph_outlines(tmp_path: Path):
    body = (
        '<rect x="0" y="0" width="1000" height="1000" fill="none"/>'
        '<rect x="0" y="0" width="5" height="5" style="display:none"/>'
        '<g fill="none"><rect x="1" y="1" width="9" height="9"/></g>'
        '<rect x="100" y="100" width="50" height="50"/>'
    )

    assert _draw(tmp_path, body) == (100, 100, 150, 150)


def test_viewbox_origin_shifts_the_drawing(tmp_path: Path):
    assert _draw(tmp_path, '<rect x="100" y="300" width="50" height="50"/>', "100 200 1000 1000") == (0, 100, 50, 150)


def _store(tmp_path: Path) -> r.ChangesetStore:
    (tmp_path / ".changeset").mkdir()
    (tmp_path / ".changeset/config.json").write_text(TOOL_CONFIG, encoding="utf-8")

    return r.ChangesetStore(tmp_path, r.ReleaseConfig.load(tmp_path))


def test_changeset_keeps_strongest_bump_and_ignores_blank_lines(tmp_path: Path):
    store = _store(tmp_path)
    path = tmp_path / ".changeset/a.md"
    path.write_text('---\n"demo": minor\n\n"demo": patch\n---\n\nText.\n', encoding="utf-8")

    assert store.parse(path).bump == "minor"


def test_version_file_keeps_crlf_and_ignores_other_tables(tmp_path: Path):
    _store(tmp_path)
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_bytes(b'[project]\r\nname = "demo"\r\n\r\n[tool.other]\r\nversion = "9.9.9"\r\n')
    version_file = VersionFile(tmp_path, r.ReleaseConfig.load(tmp_path))

    with pytest.raises(r.ReleaseError):
        version_file.read()

    with pytest.raises(r.ReleaseError):
        version_file.write("1.0.0")

    pyproject.write_bytes(b'[project]\r\nname = "demo"\r\nversion = "0.0.1"\r\n')
    version_file.write("0.0.2")

    assert pyproject.read_bytes() == b'[project]\r\nname = "demo"\r\nversion = "0.0.2"\r\n'
