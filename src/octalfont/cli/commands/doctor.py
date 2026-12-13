"""``octalfont doctor``."""

from __future__ import annotations

import argparse
import platform
from pathlib import Path

from ... import __version__
from ...tools import find_tool
from ...ui import Reporter
from .base import Command


class DoctorCommand(Command):
    """Tell which tool is running and what the environment lacks."""

    name = "doctor"
    help = "show which octalfont runs and check the environment"

    def run(self, args: argparse.Namespace, ui: Reporter) -> int:
        """Report versions, programs and font folders; fail only without git."""
        ui.info(f"octalfont {__version__} from {Path(__file__).parents[2]}")
        ui.info(f"Python {platform.python_version()} on {platform.system()}")

        git = find_tool("git")
        self._report(ui, git, "git", "install Git")
        self._report(ui, find_tool("gftools"), "gftools", "only needed to build fonts: uv run poe build <name>")

        fonts = Path(args.project) / "fonts"

        # Only the monorepo has font folders with submodules in them
        if (Path(args.project) / ".gitmodules").is_file() and fonts.is_dir():
            for directory in sorted(p for p in fonts.iterdir() if p.is_dir()):
                found = (directory / "sources" / "font.yaml").is_file()
                self._report(ui, found, f"fonts/{directory.name}", "empty submodule: uv run poe setup")

        return 0 if git else 1

    @staticmethod
    def _report(ui: Reporter, found: object, label: str, hint: str) -> None:
        if found:
            ui.success(f"{label}: ok")
        else:
            ui.warning(f"{label}: missing - {hint}")
