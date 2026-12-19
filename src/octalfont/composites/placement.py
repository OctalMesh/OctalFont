"""Where marks go on a base glyph."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from enum import Enum

import ufoLib2

from .config import CompositeConfig

# Canonical combining classes of marks that attach below the base
_BELOW_CLASSES = {202, 220, 233, 218, 222, 224}

Bounds = tuple[float, float, float, float]


class Side(str, Enum):
    """The side of the base a mark sits on."""

    ABOVE = "above"
    BELOW = "below"

    @classmethod
    def of(cls, codepoint: int) -> Side:
        """Read the side from the combining class of a mark.

        Args:
            codepoint: A combining mark.

        Returns:
            The side; marks of unlisted classes go above.
        """
        return cls.BELOW if unicodedata.combining(chr(codepoint)) in _BELOW_CLASSES else cls.ABOVE


@dataclass
class Placement:
    """Offset of one mark component.

    Attributes:
        mark: Mark glyph name.
        dx: Horizontal offset.
        dy: Vertical offset.
        side: Side of the base.
    """

    mark: str
    dx: float
    dy: float
    side: Side


class MarkPlacer:
    """Stacks marks on a base using bounding boxes."""

    def __init__(self, font: ufoLib2.Font, cfg: CompositeConfig) -> None:
        """Create a placer.

        Args:
            font: Font holding the base and mark outlines.
            cfg: Placement settings.
        """
        self.font = font
        self.cfg = cfg

    def bounds(self, name: str) -> Bounds | None:
        """Measure a glyph.

        Args:
            name: Glyph name.

        Returns:
            ``(xMin, yMin, xMax, yMax)``, or ``None`` without an outline.
        """
        return self.font[name].getBounds(self.font.layers.defaultLayer)

    def place(self, target: str, base: str, marks: list[tuple[str, int]]) -> list[Placement] | None:
        """Compute component offsets for marks stacked on a base.

        Args:
            target: Name of the resulting glyph, used to find overrides.
            base: Base glyph name.
            marks: ``(mark glyph name, mark code point)`` from the base outwards.

        Returns:
            One placement per mark, or ``None`` when something has no outline.
        """
        box = self.bounds(base)

        if box is None:
            return None

        manual = self.cfg.anchors.get(base, {})
        center_x, top_y, bottom_y = (box[0] + box[2]) / 2, box[3], box[1]

        if "top" in manual:
            center_x, top_y = manual["top"]

        if "bottom" in manual:
            bottom_y = manual["bottom"][1]

        overrides = self.cfg.overrides.get(target, {})
        stacked = dict.fromkeys(Side, 0)
        placements: list[Placement] = []

        for mark, codepoint in marks:
            mark_box = self.bounds(mark)

            if mark_box is None:
                return None

            defaults = self.cfg.marks.get(mark, {})
            override = overrides.get(mark, {})
            side = Side(override.get("side") or defaults.get("side") or Side.of(codepoint))
            mark_width = mark_box[2] - mark_box[0]
            anchor_x = {
                "left": box[0] + mark_width / 2,
                "right": box[2] - mark_width / 2,
            }.get(defaults.get("anchor_x"), center_x)

            default_gap = self.cfg.stack_gap if stacked[side] else self.cfg.gap
            gap = override.get("gap", defaults.get("gap", default_gap))
            shift_y = override.get("dy", 0)

            if side is Side.ABOVE:
                dy = top_y + gap - mark_box[1]
                top_y = mark_box[3] + dy + shift_y
            else:
                dy = bottom_y - gap - mark_box[3]
                bottom_y = mark_box[1] + dy + shift_y

            stacked[side] += 1
            dx = anchor_x - (mark_box[0] + mark_box[2]) / 2 + override.get("dx", 0)
            placements.append(Placement(mark, round(dx), round(dy + shift_y), side))

        return placements

    def stack_top(self, base: str, codepoints: list[int]) -> float | None:
        """Find the highest point of a base with marks, without building a glyph.

        Args:
            base: Base glyph name.
            codepoints: Marks to stack.

        Returns:
            The height, or ``None`` when a part is missing.
        """
        names = {u: g.name for g in self.font for u in g.unicodes}
        marks = [(name, cp) for cp in codepoints if (name := names.get(cp)) is not None]

        if len(marks) != len(codepoints):
            return None

        placements = self.place("", base, marks)
        box = self.bounds(base)

        if placements is None or box is None:
            return None

        tops = (mark_box[3] + p.dy for p in placements if (mark_box := self.bounds(p.mark)) is not None)

        return max([box[3], *tops])
