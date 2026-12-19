"""``octalfont postprocess``."""

from __future__ import annotations

import argparse
from pathlib import Path

from ...config import FontConfig
from ...publish import add_meta
from ...ui import Reporter
from .base import ProjectCommand


class PostprocessCommand(ProjectCommand):
    """Finish fonts built by other means."""

    name = "postprocess"
    help = "add meta table to built fonts (TTF, OTF, WOFF2)"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare the font files."""
        parser.add_argument("fonts", nargs="+")

    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Add the ``meta`` table to each file."""
        for font in args.fonts:
            add_meta(Path(font), cfg.scripts)
            ui.success(f"meta table added: {font}")

        return 0
