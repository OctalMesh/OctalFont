"""Glyph selectors shared by ``font.yaml`` sections."""

from __future__ import annotations

import re
import unicodedata
from fnmatch import fnmatchcase

from .glyphnames import glyph_info

_CATEGORY = re.compile(r"[LMNPSZC][a-z]")


def matches(name: str, selectors: list[str]) -> bool:
    """A selector is a glyph name, a glob (``*comb``) or a Unicode category (``Lu``)."""
    uni = None

    for s in selectors:
        if fnmatchcase(name, s):
            return True

        if _CATEGORY.fullmatch(s):
            uni = uni if uni is not None else glyph_info(name).unicode

            if uni is not None and unicodedata.category(chr(uni)) == s:
                return True

    return False
