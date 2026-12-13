"""Merged outlines of glyphs."""

from __future__ import annotations

import ufoLib2
from fontTools.pens.recordingPen import DecomposingRecordingPen


def outline(ufo: ufoLib2.Font, name: str):
    """Decompose a glyph and merge its overlapping shapes.

    Args:
        ufo: The font.
        name: Glyph name.

    Returns:
        A ``pathops.Path``, or ``None`` for an empty glyph.
    """
    import pathops

    recording = DecomposingRecordingPen(ufo)
    ufo[name].draw(recording)

    if not recording.value:
        return None

    path = pathops.Path()
    recording.replay(path.getPen())
    path.simplify()

    return path
