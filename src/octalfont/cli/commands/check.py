"""``octalfont check``."""

from __future__ import annotations

import argparse

from ...check import run_checks
from ...config import FontConfig
from ...ui import Reporter
from .base import ProjectCommand


class CheckCommand(ProjectCommand):
    """Validate the project against Google Fonts rules."""

    name = "check"
    help = "check legal files, metrics and glyph coverage against GF"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare ``--cached``, the deprecated ``--rebuild`` and ``--missing``."""
        parser.add_argument("--cached", action="store_true", help="check the UFO on disk instead of rebuilding it")
        parser.add_argument("--rebuild", action="store_true", help="deprecated: rebuilding is now the default")
        parser.add_argument("--missing", action="store_true", help="list missing glyph names")

    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Run the checks; exit code 1 on any failure."""
        with ui.progress("Checking"):
            report = run_checks(cfg, args.cached)

        ui.findings(report.findings, report.missing if args.missing else {})

        return 1 if report.failed else 0
