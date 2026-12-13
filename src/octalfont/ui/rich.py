"""Colours, tables and spinners for interactive terminals."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager

from rich import box
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich.text import Text

from ..assets import TargetReport
from ..check import Finding, Level
from ..release import Changeset
from .base import Reporter, SourcesRow
from .plain import ASSET_NOTES

_LEVEL_MARKS = {Level.PASS: ("✔", "green"), Level.WARN: ("▲", "yellow"), Level.FAIL: ("✖", "red")}
_BUMP_STYLES = {"major": "bold red", "minor": "yellow", "patch": "green", "none": "dim"}


def _table(*columns: str) -> Table:
    table = Table(box=box.SIMPLE_HEAD, header_style="bold")

    for column in columns:
        table.add_column(column)

    return table


class RichReporter(Reporter):
    """The same facts as ``PlainReporter``, easier to scan."""

    def __init__(self, console: Console | None = None) -> None:
        """Create a reporter.

        Args:
            console: Target console; stdout by default.
        """
        self.console = console or Console(highlight=False)
        self.error_console = Console(stderr=True, highlight=False)

    @contextmanager
    def progress(self, message: str) -> Generator[None]:
        """Animate a spinner while the step runs."""
        with self.console.status(Text(message), spinner="dots"):
            yield

    def _marked(self, mark: str, style: str, message: str) -> Text:
        return Text.assemble((f"{mark} ", style), message)

    def info(self, message: str) -> None:
        """Print with a neutral mark."""
        self.console.print(self._marked("•", "cyan", message))

    def success(self, message: str) -> None:
        """Print with a check mark."""
        self.console.print(self._marked("✔", "green", message))

    def warning(self, message: str) -> None:
        """Print with a warning mark."""
        self.console.print(self._marked("▲", "yellow", message))

    def error(self, message: str) -> None:
        """Print in red on stderr."""
        self.error_console.print(self._marked("✖", "bold red", message))

    def problem(self, message: str, github: bool) -> None:
        """Print the problem; annotations stay plain."""
        if github:
            self.value(f"::error::{message}")
        else:
            self.console.print(self._marked("✖", "bold red", message))

    def findings(self, findings: list[Finding], missing: dict[str, list[str]]) -> None:
        """Print marked findings and a table of missing glyphs."""
        for finding in findings:
            mark, style = _LEVEL_MARKS[finding.level]
            self.console.print(self._marked(mark, style, finding.message))

        counts = [sum(f.level is level for f in findings) for level in Level]
        self.console.print(Text("\n{} passed · {} warnings · {} failed".format(*counts), style="bold"))

        if missing:
            table = _table("Glyph set", "Missing", "Glyphs")

            for name, glyphs in missing.items():
                table.add_row(name, str(len(glyphs)), Text(" ".join(glyphs)))

            self.console.print(table)

    def sources(self, rows: list[SourcesRow]) -> None:
        """Print a table of masters."""
        table = _table("Style", "Glyphs", "Composites", "Skipped")

        for row in rows:
            table.add_row(row.style, str(row.glyphs), str(row.built), str(row.skipped))

        self.console.print(table)

    def assets(self, reports: dict[str, TargetReport]) -> None:
        """Print a table of output sets."""
        table = _table("Target", "Files", *(label.capitalize() for _, label in ASSET_NOTES), "No outline")

        for name, report in reports.items():
            adjusted = (str(len(getattr(report, attribute))) for attribute, _ in ASSET_NOTES)
            table.add_row(name, str(len(report.written)), *adjusted, str(len(report.empty)))

        self.console.print(table)

    def changesets(self, changesets: list[Changeset], current: str | None, upcoming: str | None) -> None:
        """Print a table of pending changes."""
        if not changesets:
            self.success("No pending changesets.")
            return

        table = _table("Bump", "File", "Summary")

        for changeset in changesets:
            first = changeset.summary.splitlines()[0] if changeset.summary else ""
            table.add_row(Text(changeset.bump, style=_BUMP_STYLES[changeset.bump]), changeset.path.name, Text(first))

        self.console.print(table)

        if upcoming:
            self.console.print(Text.assemble("current ", current or "", " → next ", (upcoming, "bold green")))
        else:
            self.info("Nothing releasable (only empty changesets).")

    def ask(self, question: str, choices: tuple[str, ...] | None = None) -> str:
        """Prompt with highlighted choices."""
        while True:
            answer = Prompt.ask(question, choices=list(choices) if choices else None, console=self.console).strip()

            if answer:
                return answer
