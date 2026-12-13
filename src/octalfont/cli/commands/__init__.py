"""Every command of the tool, in the order ``--help`` lists them."""

from .assets import AssetsCommand
from .base import Command
from .build import BuildCommand
from .check import CheckCommand
from .distribute import NpmCommand, PackageCommand
from .doctor import DoctorCommand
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
    DoctorCommand(),
)

__all__ = ["COMMANDS", "Command"]
