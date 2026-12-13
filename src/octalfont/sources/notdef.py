"""The fallback ``.notdef`` glyph."""

from __future__ import annotations

import ufoLib2

from ..config import FontConfig

NOTDEF = ".notdef"


def ensure_notdef(ufo: ufoLib2.Font, cfg: FontConfig) -> bool:
    """Draw a framed box when no ``.notdef`` (or an empty one) was supplied.

    Args:
        ufo: Font to complete.
        cfg: Family configuration; ``notdef`` sets the shape.

    Returns:
        ``True`` if the box was generated.
    """
    if NOTDEF in ufo and ufo[NOTDEF].contours:
        return False

    glyph = ufo[NOTDEF] if NOTDEF in ufo else ufo.newGlyph(NOTDEF)
    shape = cfg.notdef
    advance = cfg.spacing.advance if cfg.is_monospace else shape.advance
    glyph.width = advance

    left, right = advance * shape.side_margin, advance * (1 - shape.side_margin)
    top, stroke = cfg.metrics.cap_height, cfg.metrics.cap_height * shape.stroke
    pen = glyph.getPen()

    # The inner rectangle runs the other way round, which cuts the hole
    frame = [((left, 0, right, top), False), ((left + stroke, stroke, right - stroke, top - stroke), True)]

    for (x0, y0, x1, y1), clockwise in frame:
        first, *rest = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        pen.moveTo(first)

        for point in reversed(rest) if clockwise else rest:
            pen.lineTo(point)

        pen.closePath()

    return True
