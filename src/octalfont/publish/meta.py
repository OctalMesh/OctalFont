"""Binary post-processing that gftools does not cover."""

from __future__ import annotations

from pathlib import Path

from fontTools.ttLib import TTFont, newTable


def add_meta(path: Path, scripts: list[str]) -> None:
    """Add the ``meta`` table with design and supported language tags.

    Args:
        path: Compiled font, rewritten in place.
        scripts: ISO 15924 script tags, used for ``dlng`` and ``slng``.
    """
    tags = ", ".join(scripts)

    with TTFont(path) as font:
        meta = newTable("meta")
        meta.data = {"dlng": tags, "slng": tags}  # ty: ignore[invalid-assignment] - meta takes a dict
        font["meta"] = meta
        font.save(path)
