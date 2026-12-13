"""Undecorated text, stable enough for logs and scripts."""

from __future__ import annotations

import sys

from ..assets import TargetReport
from ..check import Finding
from ..release import Changeset
from .base import Reporter, SourcesRow

ASSET_NOTES = (("shifted", "moved into the padding"), ("scaled", "scaled down to fit"))


class PlainReporter(Reporter):
    """One line per fact."""

    def info(self, message: str) -> None:
        """Print the message."""
        print(message)

    def success(self, message: str) -> None:
        """Print the message."""
        print(message)

    def warning(self, message: str) -> None:
        """Print with a ``warning:`` prefix."""
        print("warning:", message)

    def error(self, message: str) -> None:
        """Print to stderr."""
        print(message, file=sys.stderr)

    def problem(self, message: str, github: bool) -> None:
        """Print an error line or annotation."""
        print(f"::error::{message}" if github else f"error: {message}")

    def findings(self, findings: list[Finding], missing: dict[str, list[str]]) -> None:
        """Print ``[LEVEL] message`` lines."""
        for finding in findings:
            print(finding)

        for name, glyphs in missing.items():
            print(f"\n{name}: missing {len(glyphs)}\n  " + " ".join(glyphs))

    def sources(self, rows: list[SourcesRow]) -> None:
        """Print one line per master."""
        for row in rows:
            print(
                f"{row.style}: {row.glyphs} glyphs, {row.built} composites built, "
                f"{row.skipped} skipped (missing base/marks)"
            )

    def assets(self, reports: dict[str, TargetReport]) -> None:
        """Print file counts and adjusted glyphs."""
        for name, report in reports.items():
            print(f"{name}: {len(report.written)} file(s)")

            for attribute, label in ASSET_NOTES:
                glyphs = getattr(report, attribute)

                if glyphs:
                    print(f"  {label} ({len(glyphs)}): {' '.join(glyphs)}")

            if report.empty:
                print(f"  skipped, no outline: {' '.join(report.empty)}")

    def changesets(self, changesets: list[Changeset], current: str | None, upcoming: str | None) -> None:
        """Print the pending list."""
        if not changesets:
            print("No pending changesets.")
            return

        for changeset in changesets:
            first = changeset.summary.splitlines()[0] if changeset.summary else ""
            print(f"{changeset.bump:<6} {changeset.path.name}  {first}")

        if upcoming:
            print(f"\ncurrent {current} -> next {upcoming}")
        else:
            print("\nNothing releasable (only empty changesets).")

    def ask(self, question: str, choices: tuple[str, ...] | None = None) -> str:
        """Read a line from the terminal."""
        suffix = f" [{'/'.join(choices)}]" if choices else ""

        while True:
            answer = input(f"{question}{suffix}: ").strip()

            if answer and (not choices or answer in choices):
                return answer

            print("  please answer with one of: " + ", ".join(choices) if choices else "  a value is required")
