"""Every command of the tool, in the order ``--help`` lists them."""

from .assets import AssetsCommand
from .base import Command
from .build import BuildCommand
from .check import CheckCommand
from .distribute import NpmCommand, PackageCommand
from .postprocess import PostprocessCommand
from .release import ReleaseCommand
from .sources import SourcesCommand

COMMANDS: tuple[Command, ...] = (
    SourcesCommand(),
    CheckCommand(),
    PostprocessCommand(),
    BuildCommand(),
    PackageCommand(),
    NpmCommand(),
    AssetsCommand(),
    ReleaseCommand(),
)

__all__ = ["COMMANDS", "Command"]
