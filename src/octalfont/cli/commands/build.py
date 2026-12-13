"""``octalfont build``."""

from __future__ import annotations

import argparse
import shutil
import subprocess

from ...config import FontConfig
from ...publish import add_meta
from ...sources import SourceBuilder
from ...ui import Reporter
from .base import ProjectCommand

_MISSING_TOOL = 2


class BuildCommand(ProjectCommand):
    """Compile the fonts."""

    name = "build"
    help = "sources + gftools builder + postprocess"

    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Generate sources, run gftools and add the ``meta`` table."""
        with ui.progress("Building sources"):
            SourceBuilder(cfg).build()

        builder = shutil.which("gftools")

        if not builder:
            ui.error("gftools not found. Install the build extra: pip install 'octalfont[build]'")
            return _MISSING_TOOL

        # gftools prints its own progress, so no spinner around it
        subprocess.run([builder, "builder", str(cfg.sources / "config.yaml")], check=True)
        fonts = sorted((cfg.root / "fonts").rglob("*.ttf"))

        for font in fonts:
            add_meta(font, cfg.scripts)

        ui.success(f"built {len(fonts)} TTF file(s) in fonts/")

        return 0
