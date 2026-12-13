"""Anchors for the glyphs that have no precomposed form.

``top`` / ``bottom`` on letters and ``_top`` / ``_bottom`` on marks are written
into the UFO so ufo2ft generates ``mark`` / ``mkmk`` GPOS for such sequences.
"""

from __future__ import annotations

import ufoLib2

from ..glyphs import glyph_info
from .config import CompositeConfig
from .placement import Bounds, Side

_MANAGED = {"top", "bottom", "_top", "_bottom"}


def _add(glyph, name: str, x: float, y: float) -> None:
    glyph.appendAnchor({"name": name, "x": round(x), "y": round(y)})


def _mark_anchors(glyph, box: Bounds, side: Side, cfg: CompositeConfig) -> None:
    center_x = (box[0] + box[2]) / 2

    if side is Side.ABOVE:
        _add(glyph, "_top", center_x, box[1])
        _add(glyph, "top", center_x, box[3] + cfg.stack_gap)
    else:
        _add(glyph, "_bottom", center_x, box[3])
        _add(glyph, "bottom", center_x, box[1] - cfg.stack_gap)


def _letter_anchors(glyph, box: Bounds, cfg: CompositeConfig) -> None:
    center_x = (box[0] + box[2]) / 2
    manual = cfg.anchors.get(glyph.name, {})

    _add(glyph, "top", *manual.get("top", (center_x, box[3] + cfg.gap)))
    _add(glyph, "bottom", *manual.get("bottom", (center_x, box[1] - cfg.gap)))


def write_anchors(font: ufoLib2.Font, cfg: CompositeConfig) -> None:
    """Add anchors to drawn letters and combining marks.

    Args:
        font: Font to annotate in place; composites are skipped.
        cfg: Composite settings.
    """
    for glyph in font:
        name = glyph.name

        if glyph.components or name is None:
            continue

        box = glyph.getBounds(font.layers.defaultLayer)

        if box is None:
            continue

        info = glyph_info(name)
        glyph.anchors = [a for a in glyph.anchors if a.name not in _MANAGED]

        if info.is_nonspacing_mark and info.unicode is not None:
            side = Side(cfg.marks.get(name, {}).get("side") or Side.of(info.unicode))
            _mark_anchors(glyph, box, side, cfg)
        elif info.is_letter:
            _letter_anchors(glyph, box, cfg)
