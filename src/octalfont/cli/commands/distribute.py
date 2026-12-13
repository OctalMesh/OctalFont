"""``octalfont package`` and ``octalfont npm``."""

from __future__ import annotations

import argparse
from pathlib import Path

from ...config import FontConfig
from ...publish import make_archive
from ...ui import Reporter
from ...web import build_package
from .base import ProjectCommand


class PackageCommand(ProjectCommand):
    """Archive for a GitHub Release."""

    name = "package"
    help = "zip fonts/ and legal files in the Google Fonts upstream layout"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare ``--out``."""
        parser.add_argument("--out", default="dist", help="output directory (default: dist)")

    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Print the path of the archive."""
        ui.value(str(make_archive(cfg, Path(args.out))))

        return 0


class NpmCommand(ProjectCommand):
    """Web font package."""

    name = "npm"
    help = "build a self-hostable npm package (WOFF2 + CSS) from fonts/"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare ``--out``."""
        parser.add_argument("--out", default="dist/npm", help="output directory (default: dist/npm)")

    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Print the path of the package."""
        ui.value(str(build_package(cfg, Path(args.out))))

        return 0
