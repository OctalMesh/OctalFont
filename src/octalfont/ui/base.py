"""What commands can say."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass

from ..assets import TargetReport
from ..check import Finding
from ..release import Changeset


@dataclass
class SourcesRow:
    """Summary of one built master.

    Attributes:
        style: Style name.
        glyphs: Glyph count.
        built: Composites built.
        skipped: Composites lacking a base or mark.
    """

    style: str
    glyphs: int
    built: int
    skipped: int


class Reporter(ABC):
    """Presentation of command results."""

    def value(self, text: str) -> None:
        """Print machine-readable output that scripts capture; never decorated.

        Args:
            text: A version, path or changelog section.
        """
        print(text)

    @contextmanager
    def progress(self, message: str) -> Generator[None]:
        """Show that a long step is running.

        Args:
            message: What is happening.
        """
        yield

    @abstractmethod
    def info(self, message: str) -> None:
        """Report a neutral fact."""

    @abstractmethod
    def success(self, message: str) -> None:
        """Report a successful result."""

    @abstractmethod
    def warning(self, message: str) -> None:
        """Report a non-fatal problem."""

    @abstractmethod
    def error(self, message: str) -> None:
        """Report a fatal problem on stderr."""

    @abstractmethod
    def problem(self, message: str, github: bool) -> None:
        """Report a failed gate.

        Args:
            message: What is wrong.
            github: Emit a GitHub Actions annotation.
        """

    @abstractmethod
    def findings(self, findings: list[Finding], missing: dict[str, list[str]]) -> None:
        """Show check results and, if requested, missing glyphs."""

    @abstractmethod
    def sources(self, rows: list[SourcesRow]) -> None:
        """Show what a source build produced."""

    @abstractmethod
    def assets(self, reports: dict[str, TargetReport]) -> None:
        """Show what an asset export produced."""

    @abstractmethod
    def changesets(self, changesets: list[Changeset], current: str | None, upcoming: str | None) -> None:
        """Show pending changesets and the version they lead to."""

    @abstractmethod
    def ask(self, question: str, choices: tuple[str, ...] | None = None) -> str:
        """Prompt until a valid answer is given."""
