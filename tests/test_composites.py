import ufoLib2

from octalfont.composites import CompositeConfig, MarkPlacer, build_composites


def _font():
    f = ufoLib2.Font()

    for name, cp, box in [("A", 0x41, (0, 0, 700, 700)), ("acutecomb", 0x301, (-100, 400, 100, 700))]:
        g = f.newGlyph(name)
        g.unicodes = [cp]
        g.width = 0 if name.endswith("comb") else 850
        pen = g.getPen()
        x0, y0, x1, y1 = box

        pen.moveTo((x0, y0))
        pen.lineTo((x1, y0))
        pen.lineTo((x1, y1))
        pen.lineTo((x0, y1))
        pen.closePath()

    return f


def test_mark_sits_above_with_gap():
    f = _font()
    cfg = CompositeConfig(gap=40)
    (p,) = MarkPlacer(f, cfg).place("Aacute", "A", [("acutecomb", 0x301)])

    assert p.dy == 700 + 40 - 400 and p.dx == 350


def test_override_moves_mark():
    f = _font()
    cfg = CompositeConfig(gap=40, overrides={"Aacute": {"acutecomb": {"dx": 25, "dy": -10}}})
    (p,) = MarkPlacer(f, cfg).place("Aacute", "A", [("acutecomb", 0x301)])

    assert p.dx == 375 and p.dy == 330


def test_unicode_composite_built_and_drawn_glyph_kept():
    f = _font()
    rep = build_composites(f, CompositeConfig(), [0xC1], ["GF_Latin_Core"])

    assert "Aacute" in rep.built and f["Aacute"].width == 850


def _box(font, name, cp, top):
    g = font.newGlyph(name)
    g.unicodes = [cp]
    g.width = 850

    pen = g.getPen()
    pen.moveTo((0, 0))
    pen.lineTo((100, 0))
    pen.lineTo((100, top))
    pen.lineTo((0, top))
    pen.closePath()


def test_mark_above_i_uses_dotless_form():
    f = _font()
    _box(f, "i", 0x69, 700)
    _box(f, "idotless", 0x131, 560)

    build_composites(f, CompositeConfig(), [0xED], ["GF_Latin_Core"])

    assert f["iacute"].components[0].baseGlyph == "idotless"


def test_mark_above_i_is_not_built_without_dotless_form():
    f = _font()
    _box(f, "i", 0x69, 700)

    rep = build_composites(f, CompositeConfig(), [0xED], ["GF_Latin_Core"])

    assert "iacute" not in f and rep.missing_parts == ["iacute"]
