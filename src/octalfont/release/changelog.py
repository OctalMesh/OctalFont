"""``CHANGELOG.md``."""

from __future__ import annotations

from pathlib import Path

from .changesets import Changeset
from .git import Git

_SECTIONS = (("major", "Major Changes"), ("minor", "Minor Changes"), ("patch", "Patch Changes"))


def render_section(version: str, changesets: list[Changeset], git: Git) -> str:
    """Write the entry of one release, grouped by bump level.

    Args:
        version: Released version.
        changesets: Changes of the release.
        git: Used to prefix entries with their commit.

    Returns:
        Markdown starting with ``## <version>``.
    """
    parts = [f"## {version}\n"]

    for bump, title in _SECTIONS:
        group = [c for c in changesets if c.bump == bump]

        if not group:
            continue

        parts.append(f"### {title}\n")

        for changeset in group:
            commit = git.commit_that_added(changeset.path)
            first, *rest = changeset.summary.splitlines() or [""]
            lead = f"{commit}: " if commit else ""
            lines = [f"- {lead}{first}"] + [f"  {line}".rstrip() for line in rest]
            parts.append("\n".join(lines) + "\n")

    return "\n".join(parts)


def section_of(text: str, version: str) -> str:
    """Extract the notes of one version from changelog text.

    Args:
        text: Changelog content.
        version: Version to find.

    Returns:
        The body below ``## <version>``; empty if absent.
    """
    out: list[str] = []
    found = False

    for line in text.splitlines():
        if line.rstrip() == f"## {version}":
            found = True
        elif found and line.startswith("## "):
            break
        elif found:
            out.append(line)

    return "\n".join(out).strip("\n")


class Changelog:
    """The changelog of a repository."""

    def __init__(self, path: Path, title: str) -> None:
        """Create a handle.

        Args:
            path: The file.
            title: Top-level heading.
        """
        self.path = path
        self.header = f"# {title}\n"

    def prepend(self, section: str) -> None:
        """Insert a release above the older ones.

        Args:
            section: Output of ``render_section``.
        """
        body = ""

        if self.path.is_file():
            text = self.path.read_text(encoding="utf-8")
            body = text[len(self.header) :].lstrip("\n") if text.startswith(self.header) else text

        new = self.header + "\n" + section.rstrip("\n") + "\n" + ("\n" + body if body else "")
        self.path.write_text(new, encoding="utf-8", newline="\n")

    def section(self, version: str) -> str:
        """Read the notes of one version.

        Args:
            version: Version to find.

        Returns:
            The body below ``## <version>``; empty if absent.
        """
        if not self.path.is_file():
            return ""

        return section_of(self.path.read_text(encoding="utf-8"), version)
