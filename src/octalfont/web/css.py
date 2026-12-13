"""Stylesheets of the npm package."""

from __future__ import annotations

from ..config import FontConfig
from .faces import Face
from .subsets import unicode_range


def font_face(cfg: FontConfig, face: Face, subset: str, codepoints: set[int], stem: str) -> str:
    """Write one ``@font-face`` rule.

    Args:
        cfg: Family configuration.
        face: The font file.
        subset: Script subset.
        codepoints: Characters of the file.
        stem: Family slug used in file names.

    Returns:
        The CSS rule.
    """
    lines = [
        "@font-face {",
        f"  font-family: '{cfg.family}';",
        f"  font-style: {'italic' if face.italic else 'normal'};",
        "  font-display: swap;",
        f"  font-weight: {face.weight_css};",
    ]

    if face.stretch and face.stretch[0] != face.stretch[1]:
        lines.append(f"  font-stretch: {face.stretch[0]}% {face.stretch[1]}%;")

    lines += [
        f"  src: url(./files/{stem}-{subset}-{face.file_tag}.woff2) format('woff2');",
        f"  unicode-range: {unicode_range(codepoints)};",
        "}",
    ]

    return "\n".join(lines)


def stylesheet(cfg: FontConfig, file_name: str, rules: list[str]) -> str:
    """Join rules under the licence banner.

    Args:
        cfg: Family configuration.
        file_name: Name of the CSS file.
        rules: ``@font-face`` rules.

    Returns:
        The file content.
    """
    banner = (
        f"/* {cfg.family} {cfg.version} - {file_name}\n * {cfg.copyright}\n"
        " * SIL Open Font License 1.1 - see OFL.txt */\n"
    )

    return banner + "\n" + "\n\n".join(rules) + "\n"
