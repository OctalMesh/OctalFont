"""Google Fonts family naming rules."""

from __future__ import annotations

import re

from .. import gf

_ALLOWED = re.compile(r"[A-Za-z0-9 ]+")
_CAMEL = re.compile(r"[a-z][A-Z]")
_COLOR = re.compile(r"colou?r|colr", re.IGNORECASE)


def validate_family_name(family: str, styles: list[str]) -> list[str]:
    """Check a family name.

    Args:
        family: Family name.
        styles: Style names that will be appended to it.

    Returns:
        The violated rules; empty when the name is fine.
    """
    problems: list[str] = []

    if not _ALLOWED.fullmatch(family):
        problems.append("family name must be ASCII letters/digits/spaces only (no hyphens, underscores, accents)")

    if _CAMEL.search(family):
        problems.append("family name must not use camelCase; separate words with spaces")

    if family.isupper():
        problems.append("family name must not be all caps")

    longest = max((len(f"{family} {style}") for style in styles), default=len(family))

    if longest > gf.MAX_FULL_NAME_LENGTH:
        problems.append(f"family + style name is {longest} chars; GF limit is {gf.MAX_FULL_NAME_LENGTH}")

    if _COLOR.search(family):
        problems.append("family name must not contain 'color'/'colr'")

    return problems
