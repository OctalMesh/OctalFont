"""The built font files as CSS faces."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

from ..config import FontConfig
from ..errors import WebError

_ITALIC_SELECTION_BIT = 1  # OS/2 fsSelection
_ITALIC_STYLE_BIT = 2  # head macStyle


@dataclass
class Face:
    """One font file.

    Attributes:
        path: The TTF.
        weight: ``(min, max)``; equal for a static font.
        italic: Italic style.
        variable: Has variation axes.
        stretch: ``wdth`` percentages of a variable font.
    """

    path: Path
    weight: tuple[int, int]
    italic: bool
    variable: bool
    stretch: tuple[int, int] | None = None

    @property
    def weight_css(self) -> str:
        """``font-weight`` value."""
        low, high = self.weight
        return str(low) if low == high else f"{low} {high}"

    @property
    def key(self) -> str:
        """``400`` / ``variable``, with ``-italic`` for italic faces."""
        base = "variable" if self.variable else str(self.weight[0])
        return base + ("-italic" if self.italic else "")

    @property
    def file_tag(self) -> str:
        """Suffix of the WOFF2 file name."""
        base = "wght" if self.variable else str(self.weight[0])
        return f"{base}-{'italic' if self.italic else 'normal'}"


def read_face(path: Path) -> Face:
    """Read style information from a font.

    Args:
        path: TTF file.

    Returns:
        The face.
    """
    with TTFont(path, lazy=True, recalcTimestamp=False) as font:
        os2, head = font["OS/2"], font["head"]
        italic = bool(os2.fsSelection & _ITALIC_SELECTION_BIT) or bool(head.macStyle & _ITALIC_STYLE_BIT)  # ty: ignore[missing-attribute]
        static_weight = (os2.usWeightClass,) * 2  # ty: ignore[missing-attribute]

        if "fvar" not in font:
            return Face(path, static_weight, italic, False)

        axes = {a.axisTag: a for a in font["fvar"].axes}
        weight, width = axes.get("wght"), axes.get("wdth")

        return Face(
            path,
            (round(weight.minValue), round(weight.maxValue)) if weight else static_weight,
            italic,
            True,
            (round(width.minValue), round(width.maxValue)) if width else None,
        )


def find_faces(cfg: FontConfig) -> list[Face]:
    """Read every built font.

    Args:
        cfg: Family configuration.

    Returns:
        Faces ordered static first, upright first, by weight.

    Raises:
        WebError: Without fonts, or when two map to the same CSS face.
    """
    fonts = cfg.root / "fonts"
    paths = sorted(fonts.rglob("*.ttf")) if fonts.is_dir() else []

    if not paths:
        raise WebError(f"no built fonts in {fonts}; run `octalfont build` first")

    faces = sorted((read_face(p) for p in paths), key=lambda f: (f.variable, f.italic, f.weight))
    keys = [f.key for f in faces]
    duplicates = {k for k in keys if keys.count(k) > 1}

    if duplicates:
        raise WebError(f"several fonts map to the same CSS face: {', '.join(sorted(duplicates))}")

    return faces


def cmap_of(path: Path) -> set[int]:
    """List the characters of a font.

    Args:
        path: TTF file.

    Returns:
        Code points.
    """
    with TTFont(path, lazy=True) as font:
        return set(font["cmap"].getBestCmap())


def write_woff2(source: Path, destination: Path, codepoints: set[int]) -> None:
    """Write a WOFF2 subset of a font.

    Args:
        source: TTF file.
        destination: WOFF2 to create.
        codepoints: Characters to keep.
    """
    options = subset.Options()
    options.layout_features = ["*"]
    options.name_IDs = ["*"]  # ty: ignore[invalid-assignment]
    options.notdef_outline = True
    options.hinting = True
    options.glyph_names = False
    options.flavor = "woff2"

    with TTFont(source, recalcTimestamp=False) as font:
        subsetter = subset.Subsetter(options)
        subsetter.populate(unicodes=sorted(codepoints))
        subsetter.subset(font)

        font.flavor = "woff2"
        destination.parent.mkdir(parents=True, exist_ok=True)
        font.save(destination)
