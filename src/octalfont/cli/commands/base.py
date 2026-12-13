"""The contract of a command."""

from __future__ import annotations

import argparse
from abc import ABC, abstractmethod
from pathlib import Path
from typing import ClassVar

from ...config import FontConfig, load_config
from ...ui import Reporter


class Command(ABC):
    """One sub-command of ``octalfont``."""

    name: ClassVar[str]
    help: ClassVar[str]

    def register(self, subparsers) -> None:
        """Attach the command to a parser.

        Args:
            subparsers: Result of ``add_subparsers``.
        """
        parser = subparsers.add_parser(self.name, help=self.help)
        self.add_arguments(parser)
        parser.set_defaults(command=self)

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:  # noqa: B027 - optional hook
        """Declare options; none by default.

        Args:
            parser: Parser of this command.
        """

    @abstractmethod
    def run(self, args: argparse.Namespace, ui: Reporter) -> int:
        """Execute.

        Args:
            args: Parsed arguments.
            ui: Output.

        Returns:
            The exit code.
        """


class CommandGroup(Command):
    """A command that only holds sub-commands."""

    commands: ClassVar[tuple[Command, ...]]

    def register(self, subparsers) -> None:
        """Attach the group and its members."""
        parser = subparsers.add_parser(self.name, help=self.help)
        nested = parser.add_subparsers(dest=f"{self.name}_cmd", required=True)

        for command in self.commands:
            command.register(nested)

    def run(self, args: argparse.Namespace, ui: Reporter) -> int:
        """Never called: argparse requires a member."""
        raise NotImplementedError


class ProjectCommand(Command):
    """A command that needs ``font.yaml``."""

    def run(self, args: argparse.Namespace, ui: Reporter) -> int:
        """Load the configuration and delegate to ``execute``."""
        return self.execute(load_config(Path(args.project)), args, ui)

    @abstractmethod
    def execute(self, cfg: FontConfig, args: argparse.Namespace, ui: Reporter) -> int:
        """Execute with a loaded project.

        Args:
            cfg: Family configuration.
            args: Parsed arguments.
            ui: Output.

        Returns:
            The exit code.
        """
