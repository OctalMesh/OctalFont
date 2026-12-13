"""What a glyph name means.

SVG file stems use GF *nice names* (``Zhe-cy``, ``guillemetleft``,
``caroncomb.alt``), which glyphsLib resolves to code points, categories and
production names. This replaces a hand-maintained filename table.
"""

from __future__ import annotations

import functools
import unicodedata
from dataclasses import dataclass

from glyphsLib.glyphdata import get_glyph


@dataclass(frozen=True)
class GlyphInfo:
    """Unicode facts about one glyph name.

    Attributes:
        name: The nice glyph name.
        unicode: Its code point, or ``None`` for unencoded glyphs.
        category: glyphsLib category such as ``Letter`` or ``Mark``.
        subcategory: glyphsLib subcategory such as ``Nonspacing``.
    """

    name: str
    unicode: int | None
    category: str | None
    subcategory: str | None

    @property
    def is_nonspacing_mark(self) -> bool:
        """Whether the glyph is a combining mark without its own advance."""
        return self.category == "Mark" and self.subcategory == "Nonspacing"

    @property
    def is_letter(self) -> bool:
        """Whether the glyph is a letter."""
        return self.category == "Letter"


@functools.cache
def glyph_info(name: str) -> GlyphInfo:
    """Resolve a nice glyph name to its Unicode value and category.

    Args:
        name: A glyph name such as ``Aacute``.

    Returns:
        The resolved information; unknown names have ``None`` fields.
    """
    glyph = get_glyph(name)
    codepoint = int(glyph.unicode, 16) if glyph.unicode else None

    return GlyphInfo(name, codepoint, glyph.category, glyph.subCategory)


def decompose(codepoint: int) -> list[int] | None:
    """Canonically decompose (NFD) a character.

    Args:
        codepoint: The precomposed character.

    Returns:
        The base followed by its marks, or ``None`` if the character is atomic.
    """
    parts = unicodedata.normalize("NFD", chr(codepoint))

    if len(parts) <= 1:
        return None

    return [ord(char) for char in parts]
