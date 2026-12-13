"""Sub-folders of an output set.

Folders also keep ``A.png`` and ``a.png`` apart on case-insensitive disks.
"""

from __future__ import annotations

import unicodedata

from ..glyphs import glyph_info

_BY_CATEGORY = {
    "Lu": "uppercase",
    "Ll": "lowercase",
    "Nd": "digits",
    "Mn": "marks",
    "Sk": "marks",
    "Lm": "marks",
    "Zs": "punctuation",
}


def group_of(name: str, source_folders: dict[str, str]) -> str:
    """Pick the folder of a glyph.

    Args:
        name: Glyph name.
        source_folders: Folder of the source SVG per glyph.

    Returns:
        The source folder, or one derived from the Unicode category.
    """
    if name in source_folders:
        return source_folders[name]

    codepoint = glyph_info(name).unicode

    if codepoint is None:
        return "other"

    category = unicodedata.category(chr(codepoint))

    return _BY_CATEGORY.get(category) or ("punctuation" if category.startswith("P") else "symbols")
