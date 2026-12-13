"""Split the character set by script."""

from __future__ import annotations

from ..config import FontConfig

LATIN = "latin"
# Later entries win in CSS, so latin comes last; unknown subsets go first
_ORDER = ("cyrillic", "vietnamese", LATIN)
# Checked in this order: "GF_Latin_Vietnamese" is vietnamese, not latin
_SCRIPTS = ("vietnamese", "cyrillic", LATIN)


def subset_of(glyphset: str) -> str:
    """Name the subset a glyph set belongs to.

    Args:
        glyphset: E.g. ``GF_Cyrillic_Plus``.

    Returns:
        ``latin``, ``cyrillic``, ``vietnamese`` or the set name without ``gf_``.
    """
    lower = glyphset.lower()

    return next((script for script in _SCRIPTS if script in lower), lower.removeprefix("gf_"))


def unicode_range(codepoints: set[int]) -> str:
    """Write a compact CSS ``unicode-range``: ``U+0020-007E,U+00A0``.

    Args:
        codepoints: Characters to include.

    Returns:
        The value.
    """
    runs: list[list[int]] = []

    for codepoint in sorted(codepoints):
        if runs and codepoint == runs[-1][-1] + 1:
            runs[-1].append(codepoint)
        else:
            runs.append([codepoint])

    return ",".join(_range(run[0], run[-1]) for run in runs)


def _range(first: int, last: int) -> str:
    return f"U+{first:04X}" if first == last else f"U+{first:04X}-{last:04X}"


def subset_codepoints(cfg: FontConfig, available: set[int]) -> dict[str, set[int]]:
    """Find what each subset really contains; latin wins overlaps.

    Args:
        cfg: Family configuration.
        available: Characters present in the built fonts.

    Returns:
        Non-empty subsets in CSS order.
    """
    groups: dict[str, set[int]] = {}

    for glyphset in cfg.glyphsets:
        groups.setdefault(subset_of(glyphset), set()).update(cfg.glyphset_repository.unicodes(glyphset))

    # custom glyphs (logos) belong to no glyph set; ship them with latin
    groups.setdefault(LATIN, set()).update(cp for cps in cfg.codepoints.values() for cp in cps)

    latin = groups[LATIN]
    result: dict[str, set[int]] = {}

    for name, codepoints in groups.items():
        kept = (codepoints if name == LATIN else codepoints - latin) & available
        kept.discard(0)

        if kept:
            result[name] = kept

    return dict(sorted(result.items(), key=lambda item: _ORDER.index(item[0]) if item[0] in _ORDER else -1))
