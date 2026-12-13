"""Parse the arguments and run a command."""

from __future__ import annotations

import argparse

from .. import __version__
from ..errors import OctalFontError
from ..ui import create_reporter
from .commands import COMMANDS

_USAGE_ERROR = 2


def create_parser() -> argparse.ArgumentParser:
    """Build the parser with every registered command.

    Returns:
        The parser.
    """
    parser = argparse.ArgumentParser(prog="octalfont", description="``octalfont`` command line interface.")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("-C", "--project", default=".", help="font repository root or path to font.yaml")
    parser.add_argument("--plain", action="store_true", help="no colours, tables or spinners")
    subparsers = parser.add_subparsers(dest="cmd", required=True)

    for command in COMMANDS:
        command.register(subparsers)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the tool.

    Args:
        argv: Arguments without the program name; ``sys.argv`` by default.

    Returns:
        The exit code.
    """
    args = create_parser().parse_args(argv)
    ui = create_reporter(args.plain)

    try:
        return args.command.run(args, ui)
    except OctalFontError as exc:
        ui.error(str(exc))
        return _USAGE_ERROR
