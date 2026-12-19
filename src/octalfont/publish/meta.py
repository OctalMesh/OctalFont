"""Binary post-processing that gftools does not cover."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from fontTools.ttLib import TTFont, newTable

# Formats gftools-builder can produce; each needs the same post-processing
BUILT_SUFFIXES = (".ttf", ".otf", ".woff2")


def add_meta(path: Path, scripts: list[str]) -> None:
    """Add the ``meta`` table with design and supported language tags.

    Works on TTF, OTF and WOFF2 (the latter needs ``brotli``).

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


def find_built_fonts(fonts_dir: Path) -> list[Path]:
    """List every compiled font below a directory.

    Args:
        fonts_dir: The ``fonts/`` directory of a family.

    Returns:
        TTF, OTF and WOFF2 files, sorted.
    """
    return sorted(p for p in fonts_dir.rglob("*") if p.is_file() and p.suffix.lower() in BUILT_SUFFIXES)


def add_meta_to_all(fonts_dir: Path, scripts: list[str]) -> Counter[str]:
    """Add the ``meta`` table to every built font, whatever its format.

    Args:
        fonts_dir: The ``fonts/`` directory of a family.
        scripts: ISO 15924 script tags.

    Returns:
        Number of processed files per upper-case format name, e.g. ``TTF``.
    """
    counts: Counter[str] = Counter()

    for path in find_built_fonts(fonts_dir):
        add_meta(path, scripts)
        counts[path.suffix.lstrip(".").upper()] += 1

    return counts
