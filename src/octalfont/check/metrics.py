"""Vertical metrics against the drawn glyphs and the GF recommendations."""

from __future__ import annotations

from .. import gf
from ..composites import MarkPlacer
from .base import Check, CheckContext, Finding, Level


def _passes(condition: bool, message: str) -> Finding:
    return Finding(Level.PASS if condition else Level.WARN, message)


class MetricsCheck(Check):
    """Ascender, descender and win metrics."""

    def run(self, context: CheckContext) -> list[Finding]:
        """Measure the master and compare.

        Args:
            context: Project under test.

        Returns:
            One finding per rule.
        """
        ufo, metrics = context.ufo, context.cfg.metrics
        layer = ufo.layers.defaultLayer
        boxes = [box for glyph in ufo if (box := glyph.getBounds(layer))]
        deepest = min((box[1] for box in boxes), default=0)
        tallest = max((box[3] for box in boxes), default=0)

        total = (metrics.ascender - metrics.descender) / metrics.upm
        above_caps = metrics.ascender - metrics.cap_height

        findings = [
            _passes(
                gf.MIN_LINE_HEIGHT <= total <= gf.MAX_LINE_HEIGHT,
                f"ascender+|descender| = {total:.0%} of UPM "
                f"(GF recommends {gf.MIN_LINE_HEIGHT * 100:.0f}-{gf.MAX_LINE_HEIGHT:.0%})",
            ),
            _passes(
                above_caps == -metrics.descender,
                f"caps centred in the line: ascender-cap={above_caps}, |descender|={-metrics.descender}",
            ),
            self._ascender(metrics.ascender, tallest),
            self._vietnamese(metrics.ascender, self._stack_height(context)),
        ]

        if -metrics.descender < -deepest:
            message = f"descender {metrics.descender} is shallower than the deepest glyph ({deepest:.0f})"
            findings.append(Finding(Level.WARN, message))

        win_ascent = ufo.info.openTypeOS2WinAscent or 0
        win_descent = ufo.info.openTypeOS2WinDescent or 0
        findings.append(Finding(Level.PASS, f"win metrics (family-wide): ascent={win_ascent}, descent={win_descent}"))

        return findings

    @staticmethod
    def _ascender(ascender: int, tallest: float) -> Finding:
        if ascender < tallest:
            return Finding(
                Level.WARN,
                f"tallest glyph reaches {tallest:.0f}, above ascender {ascender}: "
                "accents will crowd the line (Font Bakery's own check may still pass)",
            )

        return Finding(Level.PASS, f"ascender {ascender} clears the tallest glyph ({tallest:.0f})")

    @staticmethod
    def _vietnamese(ascender: int, height: float | None) -> Finding:
        if height is None:
            return Finding(Level.WARN, "cannot estimate U+1EAE (needs A, breve and acute marks)")

        if ascender < height:
            return Finding(
                Level.WARN,
                f"U+1EAE (Vietnamese) would reach {height:.0f}, above ascender {ascender}; "
                "metrics cannot change after release, so decide on Vietnamese before 1.000",
            )

        return Finding(Level.PASS, f"ascender {ascender} covers U+1EAE (height {height:.0f})")

    @staticmethod
    def _stack_height(context: CheckContext) -> float | None:
        base = next((g.name for g in context.ufo if gf.VIETNAMESE_BASE in g.unicodes), None)

        if base is None:
            return None

        return MarkPlacer(context.ufo, context.composites).stack_top(base, list(gf.VIETNAMESE_MARKS))
