"""Glyph selectors shared by ``font.yaml`` sections."""

from __future__ import annotations

import re
import unicodedata
from fnmatch import fnmatchcase

from .info import glyph_info

_CATEGORY = re.compile(r"[LMNPSZC][a-z]")


def matches(name: str, selectors: list[str]) -> bool:
    """Test a glyph name against selectors.

    Args:
        name: Glyph name.
        selectors: Glyph names, globs (``*comb``) or Unicode categories (``Lu``).

    Returns:
        ``True`` if any selector matches.
    """
    for selector in selectors:
        if fnmatchcase(name, selector):
            return True

        if _CATEGORY.fullmatch(selector):
            codepoint = glyph_info(name).unicode

            if codepoint is not None and unicodedata.category(chr(codepoint)) == selector:
                return True

    return False
