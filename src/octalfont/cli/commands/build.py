"""``octalfont build``."""

from __future__ import annotations

import argparse
import subprocess

from ...config import FontConfig
from ...publish import add_meta
from ...sources import SourceBuilder
from ...tools import find_tool, tool_environment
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

        builder = find_tool("gftools")

        if not builder:
            ui.error(
                "gftools not found. In the monorepo run `uv run poe build <name>`; elsewhere install octalfont[build]."
            )
            return _MISSING_TOOL

        # gftools prints its own progress, so no spinner around it
        command = [builder, "builder", str(cfg.sources / "config.yaml")]
        subprocess.run(command, check=True, env=tool_environment())
        fonts = sorted((cfg.root / "fonts").rglob("*.ttf"))

        for font in fonts:
            add_meta(font, cfg.scripts)

        ui.success(f"built {len(fonts)} TTF file(s) in fonts/")

        return 0
