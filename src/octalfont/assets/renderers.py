"""File formats of the asset exporter."""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

from .framing import Frame
from .target import Target

# PNG outlines are drawn this many times larger and averaged down
_SUPERSAMPLE = 8
# Line segments used to approximate one Bezier curve
_CURVE_STEPS = 16
# Opacity from which a pixel counts as ink without antialiasing
_INK_THRESHOLD = 128
_SHORT_HEX_LENGTH = 3


class Renderer(ABC):
    """Writes one glyph to a file."""

    def __init__(self, target: Target, unit: float) -> None:
        """Create a renderer.

        Args:
            target: Output set.
            unit: Font units per artboard unit.
        """
        self.target = target
        self.unit = unit

    @abstractmethod
    def write(self, path, frame: Frame, destination: Path) -> None:
        """Render an outline.

        Args:
            path: ``pathops.Path`` or ``None`` for an empty glyph.
            frame: Visible area.
            destination: File to create.
        """


def _number(value: float) -> str:
    text = f"{value:.3f}".rstrip("0").rstrip(".")

    return "0" if text == "-0" else text


class SvgRenderer(Renderer):
    """SVG with a viewBox in the units of the source artboards."""

    def _css(self) -> str:
        if self.target.style:
            return self.target.style.strip()

        theme = self.target.theme

        if not theme:
            return ""

        css = [":root { color-scheme: light dark; }", f"svg * {{ fill: {theme.get('light', '#000')}; }}"]

        if "dark" in theme:
            css.append(f"@media (prefers-color-scheme: dark) {{ svg * {{ fill: {theme['dark']}; }} }}")

        return "\n".join(css)

    def render(self, path, frame: Frame) -> str:
        """Build the document.

        Args:
            path: Outline or ``None``.
            frame: Visible area.

        Returns:
            The SVG text.
        """
        width, height = _number(frame.width / self.unit), _number(frame.height / self.unit)
        lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">']
        css = self._css()

        if css:
            lines.append("  <style>\n" + "\n".join(f"    {c.strip()}" for c in css.splitlines()) + "\n  </style>")

        if path is not None:
            pen = SVGPathPen(None, ntos=_number)
            k = 1 / self.unit
            path.draw(TransformPen(pen, (k, 0, 0, -k, -frame.x * k, (frame.y + frame.height) * k)))
            lines.append(f'  <path d="{pen.getCommands()}"/>')

        return "\n".join([*lines, "</svg>"]) + "\n"

    def write(self, path, frame: Frame, destination: Path) -> None:
        """Save the SVG with Unix line endings."""
        destination.write_text(self.render(path, frame), encoding="utf-8", newline="\n")


class _FlattenPen(BasePen):
    """Collects contours as polygons."""

    def __init__(self) -> None:
        super().__init__()
        self.contours: list[list[tuple[float, ...]]] = []

    def _moveTo(self, pt):
        self.contours.append([pt])

    def _lineTo(self, pt):
        self.contours[-1].append(pt)

    def _curveToOne(self, pt1, pt2, pt3):
        p0 = self.contours[-1][-1]

        for i in range(1, _CURVE_STEPS + 1):
            u = i / _CURVE_STEPS
            v = 1 - u
            self.contours[-1].append(
                tuple(v**3 * p0[k] + 3 * v * v * u * pt1[k] + 3 * v * u * u * pt2[k] + u**3 * pt3[k] for k in (0, 1))
            )


def _rasterize(contours, side: int) -> bytearray:
    """Even-odd scanline fill at pixel centres; input contours must not overlap."""
    buffer = bytearray(side * side)
    edges = [(a, b) for c in contours for a, b in zip(c, c[1:] + c[:1], strict=True) if a[1] != b[1]]

    for row in range(side):
        y = row + 0.5
        crossings = sorted(
            a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            for a, b in edges
            if min(a[1], b[1]) <= y < max(a[1], b[1])
        )

        for left, right in zip(crossings[0::2], crossings[1::2], strict=False):
            start, end = max(0, math.ceil(left - 0.5)), min(side, math.ceil(right - 0.5))

            if end > start:
                buffer[row * side + start : row * side + end] = b"\xff" * (end - start)

    return buffer


def _rgb(color: str) -> list[int]:
    digits = color.lstrip("#")

    if len(digits) == _SHORT_HEX_LENGTH:
        digits = "".join(c * 2 for c in digits)

    return [int(digits[i : i + 2], 16) for i in (0, 2, 4)]


class PngRenderer(Renderer):
    """Indexed-colour PNG: one ink colour on a transparent background."""

    def render(self, path, frame: Frame):
        """Draw the image.

        Args:
            path: Outline or ``None``.
            frame: Visible area.

        Returns:
            A palette ``PIL.Image.Image``.
        """
        from PIL import Image

        size = self.target.size
        big = size * _SUPERSAMPLE
        k = big / max(frame.width, frame.height)
        pen = _FlattenPen()

        if path is not None:
            dx, dy = (big - frame.width * k) / 2, (big - frame.height * k) / 2
            path.draw(TransformPen(pen, (k, 0, 0, -k, dx - frame.x * k, dy + (frame.y + frame.height) * k)))

        mask = Image.frombytes("L", (big, big), bytes(_rasterize(pen.contours, big))).reduce(_SUPERSAMPLE)

        if not self.target.antialias:
            mask = mask.point(lambda v: 255 if v >= _INK_THRESHOLD else 0)

        rgb = _rgb(self.target.color)
        image = Image.new("P", (size, size))

        if self.target.antialias:  # palette index == opacity
            image.putdata(mask.tobytes())
            image.putpalette(rgb * 256)
            image.info["transparency"] = bytes(range(256))
        else:  # index 0 transparent, 1 ink
            image.putdata(mask.point(lambda v: 1 if v else 0).tobytes())
            image.putpalette(rgb * 2)
            image.info["transparency"] = 0

        return image

    def write(self, path, frame: Frame, destination: Path) -> None:
        """Save the optimised PNG."""
        self.render(path, frame).save(destination, optimize=True)


RENDERERS: dict[str, type[Renderer]] = {"svg": SvgRenderer, "png": PngRenderer}
