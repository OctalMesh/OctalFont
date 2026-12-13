"""Composite glyphs: a base letter plus combining marks, with tunable placement.

Precomposed letters (``Aacute``, ``Ccedilla``, ``Ắ`` ...) are derived from the
Unicode decomposition of every character in the target glyph sets. Marks are
attached by their bounding boxes (no hand-kept anchor tables), and every number
can be overridden in ``composites.yaml``::

    gap: 40            # default space between base and first mark
    stack_gap: 20      # space between stacked marks
    marks:             # per-mark defaults (by glyph name)
      cedillacomb: {gap: 0}
    overrides:         # per resulting glyph, per mark
      Aacute: {acutecomb: {dx: 10, dy: -5}}
    anchors:           # explicit base anchors for odd shapes
      J: {top: [310, 700]}
    exclude: [Ldot]    # never auto-build these
    glyphs:            # manual recipes (non-Unicode-derivable)
      dcaron: {base: d, marks: [caroncomb]}
"""

from .anchors import write_anchors
from .builder import CompositeBuilder, CompositeReport, build_composites
from .config import CompositeConfig
from .placement import MarkPlacer, Placement, Side

__all__ = [
    "CompositeBuilder",
    "CompositeConfig",
    "CompositeReport",
    "MarkPlacer",
    "Placement",
    "Side",
    "build_composites",
    "write_anchors",
]
