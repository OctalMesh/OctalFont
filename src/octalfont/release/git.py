"""The few git commands releases need."""

from __future__ import annotations

import subprocess
from pathlib import Path

from ..errors import ReleaseError


class Git:
    """Git of one working tree."""

    def __init__(self, root: Path) -> None:
        """Create a handle.

        Args:
            root: Working tree.
        """
        self.root = root

    def run(self, *args: str, check: bool = True) -> str:
        """Run a command.

        Args:
            *args: Arguments after ``git``.
            check: Raise on a non-zero exit code.

        Returns:
            Standard output.

        Raises:
            ReleaseError: If git is missing or the command fails.
        """
        try:
            result = subprocess.run(
                ["git", *args], cwd=self.root, capture_output=True, encoding="utf-8", errors="replace", check=False
            )
        except FileNotFoundError as exc:  # pragma: no cover - git is always present in CI
            raise ReleaseError("git is required for this command") from exc

        if check and result.returncode != 0:
            raise ReleaseError(f"git {' '.join(args)} failed: {result.stderr.strip()}")

        return result.stdout

    def commit_that_added(self, path: Path) -> str:
        """Find the commit that introduced a file.

        Args:
            path: A file in the working tree.

        Returns:
            The abbreviated hash, or ``""`` if unknown.
        """
        try:
            relative = path.relative_to(self.root).as_posix()

            return self.run("log", "--diff-filter=A", "--format=%h", "-n", "1", "--", relative, check=False).strip()
        except (ReleaseError, ValueError):
            return ""

    def show(self, ref: str, path: str) -> str:
        """Read a file of another revision.

        Args:
            ref: Branch, tag or commit.
            path: File path.

        Returns:
            Its content, or ``""`` if unavailable.
        """
        return self.run("show", f"{ref}:{path}", check=False)

    def changed_files(self, base: str, head: str) -> list[tuple[str, str]]:
        """List what a branch changed since it left its base.

        Args:
            base: Base revision.
            head: Head revision.

        Returns:
            ``(status letter, path)`` pairs.
        """
        output = self.run("diff", "--name-status", "--no-renames", f"{base}...{head}")

        return [(status, name) for status, _, name in (line.partition("\t") for line in output.splitlines())]

    def tags(self, pattern: str) -> list[str]:
        """List tags.

        Args:
            pattern: Glob.

        Returns:
            Tag names.
        """
        return self.run("tag", "--list", pattern).split()
