"""``octalfont build``."""

from __future__ import annotations

import argparse
import subprocess

from ...config import FontConfig
from ...errors import BuildError, ToolError
from ...publish import add_meta_to_all
from ...sources import SourceBuilder
from ...tools import find_tool, tool_environment
from ...ui import Reporter
from .base import ProjectCommand


class BuildCommand(ProjectCommand):
    """Compile the fonts."""

    name = "build"
    help = "sources + gftools builder + postprocess"

    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Generate sources, run gftools and add the ``meta`` table to every built font."""
        with ui.progress("Building sources"):
            SourceBuilder(cfg).build()

        builder = find_tool("gftools")

        if not builder:
            raise ToolError(
                "gftools not found. In the monorepo run `uv run poe build <name>`; elsewhere install octalfont[build]."
            )

        # gftools prints its own progress, so no spinner around it
        command = [builder, "builder", str(cfg.sources / "config.yaml")]

        try:
            subprocess.run(command, check=True, env=tool_environment())
        except subprocess.CalledProcessError as exc:
            raise BuildError(f"gftools builder failed with exit code {exc.returncode}") from exc

        counts = add_meta_to_all(cfg.root / "fonts", cfg.scripts)

        if not counts:
            raise BuildError("gftools produced no fonts in fonts/ (check buildTTF/buildOTF/buildWebfont in font.yaml)")

        summary = ", ".join(f"{number} {fmt}" for fmt, number in sorted(counts.items()))
        ui.success(f"built {summary} file(s) in fonts/")

        return 0
