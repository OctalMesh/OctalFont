"""Random, readable changeset file names."""

from __future__ import annotations

import random

_WORDS_A = (
    "brave",
    "calm",
    "clever",
    "cold",
    "eager",
    "fair",
    "gentle",
    "keen",
    "kind",
    "late",
    "neat",
    "quick",
    "quiet",
    "sharp",
    "silver",
    "smooth",
    "solid",
    "swift",
    "tidy",
    "warm",
)
_WORDS_B = (
    "badges",
    "comets",
    "fonts",
    "glyphs",
    "hinges",
    "kernels",
    "lines",
    "marks",
    "masters",
    "pens",
    "rivers",
    "serifs",
    "stems",
    "strokes",
    "tables",
    "tools",
    "units",
    "weights",
)
_WORDS_C = (
    "align",
    "bloom",
    "build",
    "check",
    "drift",
    "grow",
    "hold",
    "land",
    "learn",
    "move",
    "ship",
    "shine",
    "sing",
    "sleep",
    "turn",
    "walk",
    "wave",
)


def random_name(rng: random.Random | None = None) -> str:
    """Make a name such as ``calm-glyphs-land``.

    Args:
        rng: Random source.

    Returns:
        Three words joined with hyphens.
    """
    rng = rng or random.Random()

    return "-".join(rng.choice(words) for words in (_WORDS_A, _WORDS_B, _WORDS_C))
