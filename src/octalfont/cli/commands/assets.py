"""``octalfont assets``."""

from __future__ import annotations

import argparse

from ...assets import AssetExporter
from ...config import FontConfig
from ...ui import Reporter
from .base import ProjectCommand


class AssetsCommand(ProjectCommand):
    """Render SVG and PNG sets."""

    name = "assets"
    help = "render the output sets configured in font.yaml (SVG, PNG)"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare the target names."""
        parser.add_argument("targets", nargs="*", help="target names (default: all)")

    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Export and summarise."""
        with ui.progress("Rendering assets"):
            reports = AssetExporter(cfg, args.targets or None).export()

        ui.assets(reports)

        return 0
