"""Generate a family's ``assets/`` from the same glyphs the font is built from.

Every output set ("target") is described in ``font.yaml``; nothing here is
specific to a family or to a consumer such as a README or Telegram::

    assets:
      readme:   {format: svg, out: assets/svg, frame: artboard}
      telegram: {format: png, out: assets/telegram-emoji, size: 100, padding: 0.2}

Glyphs are read from the freshly built UFO, so composites are included and the
vertical position is exactly the one the font uses.
"""

from .exporter import AssetExporter, TargetReport
from .framing import Frame, frame_for
from .target import Target, load_targets

__all__ = ["AssetExporter", "Frame", "Target", "TargetReport", "frame_for", "load_targets"]
