"""Entries of the UFO ``lib`` that compilers read."""

from __future__ import annotations

import ufoLib2
from glyphsLib.glyphdata import get_glyph

from ..glyphs import glyph_info


def glyph_order(ufo: ufoLib2.Font) -> list[str | None]:
    """Order glyphs: ``.notdef``, then by code point, unencoded ones by name.

    Args:
        ufo: The font.

    Returns:
        The glyph names.
    """

    def key(glyph):
        codepoint = min(glyph.unicodes) if glyph.unicodes else float("inf")

        return glyph.name != ".notdef", codepoint, glyph.name

    return [glyph.name for glyph in sorted(ufo, key=key)]


def production_names(ufo: ufoLib2.Font) -> dict[str, str]:
    """Map nice names to the production (AGL / ``uniXXXX``) names of compiled fonts.

    Args:
        ufo: The font.

    Returns:
        Only the names that differ.
    """
    out: dict[str, str] = {}

    for glyph in ufo:
        if glyph.name is None:
            continue

        production = get_glyph(glyph.name).production_name

        if production and production != glyph.name:
            out[glyph.name] = production

    return out


def open_type_categories(ufo: ufoLib2.Font) -> dict[str, str]:
    """Classify glyphs for the GDEF table.

    Args:
        ufo: The font.

    Returns:
        ``mark`` or ``base`` per glyph name.
    """
    return {
        glyph.name: "mark" if glyph_info(glyph.name).is_nonspacing_mark else "base"
        for glyph in ufo
        if glyph.name is not None
    }
