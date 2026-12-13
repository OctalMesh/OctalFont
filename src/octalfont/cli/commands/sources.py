"""``octalfont sources``."""

from __future__ import annotations

import argparse

from ...config import FontConfig
from ...sources import SourceBuilder
from ...ui import Reporter, SourcesRow
from .base import ProjectCommand


class SourcesCommand(ProjectCommand):
    """Generate the derived sources."""

    name = "sources"
    help = "SVG -> UFO, composites, designspace, gftools config"

    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Build and summarise."""
        with ui.progress("Building sources"):
            result = SourceBuilder(cfg).build()

        masters = result.masters
        ui.sources(
            [
                SourcesRow(style, len(m.ufo), len(m.report.built), len(m.report.missing_parts))
                for style, m in masters.items()
            ]
        )

        for master in masters.values():
            for warning in master.warnings:
                ui.warning(warning)

        ui.success(f"wrote {result.designspace.relative_to(cfg.root)} and {result.config.relative_to(cfg.root)}")

        return 0
