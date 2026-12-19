"""The ``.changeset/*.md`` files."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from pathlib import Path

from ..errors import ReleaseError
from .config import CHANGESET_DIR, CONFIG_NAME, ReleaseConfig
from .names import random_name
from .versions import BUMPS, NO_BUMP

NON_CHANGESET_FILES = {"README.md", CONFIG_NAME}

_FRONT_MATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)^---[ \t]*\r?\n?(.*)\Z", re.S | re.M)
_RANK = {level: rank for rank, level in enumerate((NO_BUMP, *BUMPS))}
_NAME_ATTEMPTS = 50


@dataclass
class Changeset:
    """One recorded change.

    Attributes:
        path: The file.
        bump: Bump level; ``none`` for an empty changeset.
        summary: Changelog text.
    """

    path: Path
    bump: str
    summary: str

    @property
    def empty(self) -> bool:
        """Whether the change needs no release."""
        return self.bump == NO_BUMP


def highest_bump(changesets: list[Changeset]) -> str:
    """Find the level of the next release.

    Args:
        changesets: Pending changesets.

    Returns:
        The strongest bump, or ``none``.
    """
    return max((c.bump for c in changesets), key=_RANK.__getitem__, default=NO_BUMP)


def is_changeset_path(path: str) -> bool:
    """Tell whether a repository path is a changeset.

    Args:
        path: POSIX path relative to the root.

    Returns:
        ``True`` for changeset files.
    """
    return path.startswith(f"{CHANGESET_DIR}/") and path.endswith(".md") and Path(path).name not in NON_CHANGESET_FILES


class ChangesetStore:
    """Reads and writes the changesets of a repository."""

    def __init__(self, root: Path, cfg: ReleaseConfig) -> None:
        """Create a store.

        Args:
            root: Repository root.
            cfg: Release configuration.
        """
        self.root = root
        self.cfg = cfg
        self.directory = root / CHANGESET_DIR

    def parse(self, path: Path) -> Changeset:
        """Read one changeset.

        Args:
            path: The file.

        Returns:
            The changeset.

        Raises:
            ReleaseError: If it is malformed.
        """
        match = _FRONT_MATTER.match(path.read_text(encoding="utf-8"))

        if not match:
            raise ReleaseError(f"{path.name}: missing '---' front matter")

        front, body = match.group(1).strip(), match.group(2).strip()
        bump = NO_BUMP

        for line in filter(str.strip, front.splitlines()):
            # Repeated lines for the package keep the strongest bump instead of the last one
            bump = max(bump, self._parse_line(path.name, line), key=_RANK.__getitem__)

        if bump != NO_BUMP and not body:
            raise ReleaseError(f"{path.name}: the summary is empty")

        return Changeset(path, bump, body)

    def _parse_line(self, file_name: str, line: str) -> str:
        key, separator, value = line.partition(":")

        if not separator:
            raise ReleaseError(f"{file_name}: cannot parse front matter line '{line}'")

        key, value = key.strip().strip("\"'"), value.strip().strip("\"'")

        if key != self.cfg.name:
            raise ReleaseError(f"{file_name}: unknown package '{key}' (this repository is '{self.cfg.name}')")

        if value not in BUMPS:
            raise ReleaseError(f"{file_name}: bump must be one of {', '.join(BUMPS)}, got '{value}'")

        return self.cfg.scheme.normalize_bump(value)

    def pending(self) -> list[Changeset]:
        """Read every changeset that has not been released.

        Returns:
            Changesets ordered by file name.
        """
        if not self.directory.is_dir():
            return []

        paths = sorted(p for p in self.directory.glob("*.md") if p.name not in NON_CHANGESET_FILES)

        return [self.parse(p) for p in paths]

    def add(
        self, bump: str | None, summary: str = "", name: str | None = None, rng: random.Random | None = None
    ) -> Path:
        """Write a new changeset.

        Args:
            bump: Bump level, or ``None`` for an empty changeset.
            summary: Changelog text.
            name: File name without ``.md``; random by default.
            rng: Source of random names.

        Returns:
            The created file.

        Raises:
            ReleaseError: If the named file exists.
        """
        self.directory.mkdir(exist_ok=True)

        for _ in range(_NAME_ATTEMPTS):
            path = self.directory / f"{name or random_name(rng)}.md"

            if not path.exists():
                break

            if name:
                raise ReleaseError(f"{path.relative_to(self.root)} already exists")
        else:
            raise ReleaseError(f"could not find a free changeset name in {_NAME_ATTEMPTS} attempts; pass --name")

        front = "" if bump is None else f'"{self.cfg.name}": {bump}\n'
        body = "" if bump is None else f"\n{summary.strip()}\n"
        path.write_text(f"---\n{front}---\n{body}", encoding="utf-8", newline="\n")

        return path
