"""Turn a folder of glyph SVGs into UFO glyphs."""

from __future__ import annotations

from pathlib import Path

import ufoLib2
from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

from ..config import FontConfig
from ..glyphs import GlyphInfo, glyph_info
from .svg import draw_svg, svg_height

# Decimal places kept in outline coordinates
_PRECISION = 3


class SvgImporter:
    """Imports SVG drawings; the file stem is the GF nice glyph name."""

    def __init__(self, cfg: FontConfig) -> None:
        """Create an importer.

        Args:
            cfg: Family configuration.
        """
        self.cfg = cfg
        self.scale = cfg.metrics.cap_height / cfg.svg.artboard

    def import_dir(self, ufo: ufoLib2.Font, svg_dir: Path) -> list[str]:
        """Import every ``*.svg`` below a directory.

        Args:
            ufo: Font that receives the glyphs.
            svg_dir: Directory to scan recursively.

        Returns:
            Warnings about unknown glyph names.
        """
        warnings: list[str] = []

        for path in sorted(svg_dir.rglob("*.svg")):
            name = path.stem
            info = glyph_info(name)
            custom = self.cfg.codepoints.get(name)

            if custom is None and info.unicode is None and info.category is None and name != ".notdef":
                warnings.append(f"{path.name}: unknown glyph name '{name}' (kept unencoded)")

            glyph = ufo.newGlyph(name)

            if custom is not None:
                glyph.unicodes = custom
            elif info.unicode is not None:
                glyph.unicodes = [info.unicode]

            self._draw(glyph, path, info)

        return warnings

    def _draw(self, glyph, path: Path, info: GlyphInfo) -> None:
        recording = RecordingPen()
        baseline = self.cfg.svg.baseline(info.name, svg_height(path, self.cfg.svg.artboard))
        # SVG y grows downwards and the baseline becomes y=0
        to_font = Transform(self.scale, 0, 0, -self.scale, 0, baseline * self.scale)
        body = draw_svg(path, recording, to_font) * self.scale
        advance, dx = self._horizontal_metrics(body, info)

        recording.replay(TransformPen(glyph.getPen(), (1, 0, 0, 1, round(dx, _PRECISION), 0)))
        glyph.width = advance

        for contour in glyph.contours:
            for point in contour.points:
                point.x, point.y = round(point.x, _PRECISION), round(point.y, _PRECISION)

    def _horizontal_metrics(self, body: float, info: GlyphInfo) -> tuple[int, float]:
        """Return the advance width and the horizontal shift of a drawing."""
        spacing = self.cfg.spacing

        if self.cfg.is_monospace:
            advance = spacing.advance
            dx = (advance - body) / 2
        else:
            advance = round(body + spacing.lsb + spacing.rsb)
            dx = spacing.lsb

        if info.is_nonspacing_mark and spacing.zero_width_marks:
            return 0, dx - advance / 2

        return round(advance), dx
