"""The visible area of a rendered glyph."""

from __future__ import annotations

from typing import NamedTuple

from ..config import FontConfig
from .target import Target

# Overflow smaller than this (font units) is invisible in vector output
_VECTOR_TOLERANCE = 0.5


class Frame(NamedTuple):
    """Visible area in font units.

    Attributes:
        x: Left edge.
        y: Bottom edge.
        width: Width.
        height: Height.
        adjusted: ``""``, ``"shifted"`` or ``"scaled"``; only fixed frames change.
    """

    x: float
    y: float
    width: float
    height: float
    adjusted: str = ""


def _base_frame(cfg: FontConfig, target: Target, advance: float) -> tuple[float, float, float]:
    """Return ``(x, y, side)`` of the square canvas before looking at the ink."""
    side = cfg.metrics.cap_height  # the artboard in font units

    if target.format != "png":
        padding = target.padding * side

        return advance / 2 - (side + 2 * padding) / 2, -padding, side + 2 * padding

    # Snap the artboard to whole pixels so that straight strokes stay sharp
    artboard_px = round(target.size / (1 + 2 * target.padding))
    lead_px = (target.size - artboard_px + 1) // 2
    unit = side / artboard_px
    size = target.size * unit

    return advance / 2 - side / 2 - lead_px * unit, side + lead_px * unit - size, size


def frame_for(cfg: FontConfig, target: Target, advance: float, ink) -> Frame:
    """Choose the visible area of one glyph.

    Args:
        cfg: Family configuration.
        target: Output set.
        advance: Advance width of the glyph.
        ink: ``(xMin, yMin, xMax, yMax)`` of the outline, or ``None``.

    Returns:
        The frame.
    """
    x, y, size = _base_frame(cfg, target, advance)

    if ink is None:
        return Frame(x, y, size, size)

    xmin, ymin, xmax, ymax = ink

    if target.frame == "artboard":
        left, bottom = min(x, xmin), min(y, ymin)

        return Frame(left, bottom, max(x + size, xmax) - left, max(y + size, ymax) - bottom)

    # ignore overflow below one pixel
    eps = size / target.size if target.format == "png" else _VECTOR_TOLERANCE

    if xmin >= x - eps and ymin >= y - eps and xmax <= x + size + eps and ymax <= y + size + eps:
        return Frame(x, y, size, size)

    # Does not fit: first borrow the padding, then zoom out if still too big
    new = max(size, xmax - xmin, ymax - ymin)
    x, y = x - (new - size) / 2, y - (new - size) / 2
    x = min(max(x, xmax - new), xmin)
    y = min(max(y, ymax - new), ymin)

    return Frame(x, y, new, new, "scaled" if new > size + eps else "shifted")
