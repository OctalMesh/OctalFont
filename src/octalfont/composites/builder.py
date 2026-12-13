"""Create composite glyphs from manual recipes and Unicode decompositions."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field

import ufoLib2
from ufoLib2.objects import Component

from ..glyphs import GlyphSets, decompose, glyph_info
from .config import CompositeConfig
from .placement import MarkPlacer, Placement, Side

# Soft-dotted letters and the dotless forms that replace them under a mark above.
# Matched by code point: glyph names differ between conventions (idotless / dotlessi).
SOFT_DOTTED = {ord("i"): 0x0131, ord("j"): 0x0237}
# A mark in a manual recipe without a code point is treated as an acute, i.e. "above"
_UNENCODED_MARK = 0x0301


@dataclass
class CompositeReport:
    """What a build did, as lists of glyph names.

    Attributes:
        built: Created composites.
        skipped_drawn: Left alone because a drawing already exists.
        missing_parts: Not built because a base or mark is missing.
    """

    built: list[str] = field(default_factory=list)
    skipped_drawn: list[str] = field(default_factory=list)
    missing_parts: list[str] = field(default_factory=list)


class CompositeBuilder:
    """Adds composite glyphs to one font."""

    def __init__(self, font: ufoLib2.Font, cfg: CompositeConfig, glyphsets: GlyphSets) -> None:
        """Create a builder.

        Args:
            font: Font to extend in place.
            cfg: Composite settings.
            glyphsets: Repository used to name new glyphs.
        """
        self.font = font
        self.cfg = cfg
        self.glyphsets = glyphsets
        self.placer = MarkPlacer(font, cfg)
        self.report = CompositeReport()
        self._cmap = {u: g.name for g in font for u in g.unicodes}

    def build(self, targets: list[int], glyphset_names: list[str]) -> CompositeReport:
        """Build manual recipes, then every derivable target.

        Args:
            targets: Code points the family wants to cover.
            glyphset_names: Sets that name those code points.

        Returns:
            The report of the run.
        """
        for name, recipe in self.cfg.glyphs.items():
            self._build_recipe(name, recipe)

        if self.cfg.auto:
            for codepoint in targets:
                self._build_decomposed(codepoint, glyphset_names)

        return self.report

    def _build_recipe(self, name: str, recipe: dict) -> None:
        if name in self.font:
            self.report.skipped_drawn.append(name)
            return

        base = recipe["base"]
        wanted = recipe.get("marks", [])
        marks = [(m, next(iter(self.font[m].unicodes), _UNENCODED_MARK)) for m in wanted if m in self.font]

        if base not in self.font or len(marks) != len(wanted):
            self.report.missing_parts.append(name)
            return

        self._compose(name, glyph_info(name).unicode, base, marks)

    def _build_decomposed(self, codepoint: int, glyphset_names: list[str]) -> None:
        parts = decompose(codepoint)

        if parts is None:
            return

        name = self.glyphsets.name_for(codepoint, *glyphset_names)

        if name in self.cfg.exclude:
            return

        if name in self.font or codepoint in self._cmap:
            self.report.skipped_drawn.append(name)
            return

        base_cp, mark_cps = parts[0], parts[1:]

        if not all(unicodedata.combining(chr(m)) for m in mark_cps):
            return

        # Never fall back to the dotted letter: the dot would collide with the mark
        if base_cp in SOFT_DOTTED and any(Side.of(m) is Side.ABOVE for m in mark_cps):
            base_cp = SOFT_DOTTED[base_cp]

        base = self._cmap.get(base_cp)
        marks = [(mark, m) for m in mark_cps if (mark := self._cmap.get(m)) is not None]

        if base is None or len(marks) != len(mark_cps):
            self.report.missing_parts.append(name)
            return

        self._compose(name, codepoint, base, marks)

    def _compose(self, name: str, codepoint: int | None, base: str, marks: list[tuple[str, int]]) -> None:
        placements = self.placer.place(name, base, marks)

        if placements is None:
            self.report.missing_parts.append(name)
            return

        self._add(name, codepoint, base, placements)
        self.report.built.append(name)

    def _add(self, name: str, codepoint: int | None, base: str, placements: list[Placement]) -> None:
        glyph = self.font.newGlyph(name)

        if codepoint is not None:
            glyph.unicodes = [codepoint]

        glyph.width = self.font[base].width
        glyph.components.append(Component(baseGlyph=base))

        for p in placements:
            glyph.components.append(Component(baseGlyph=p.mark, transformation=(1, 0, 0, 1, p.dx, p.dy)))


def build_composites(
    font: ufoLib2.Font,
    cfg: CompositeConfig,
    targets: list[int],
    glyphset_names: list[str],
    glyphsets: GlyphSets | None = None,
) -> CompositeReport:
    """Create composite glyphs in a font.

    Args:
        font: Font to extend in place.
        cfg: Composite settings.
        targets: Code points the family wants to cover.
        glyphset_names: Sets that name those code points.
        glyphsets: Repository with project overrides; bundled sets by default.

    Returns:
        The report of the run.
    """
    return CompositeBuilder(font, cfg, glyphsets or GlyphSets()).build(targets, glyphset_names)
