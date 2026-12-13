"""Version schemes and the files that store a version."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import ClassVar

from ..errors import ReleaseError

Version = tuple[int, ...]

BUMPS = ("patch", "minor", "major")
NO_BUMP = "none"

_MAX_FONT_MINOR = 999


class VersionScheme(ABC):
    """How versions look and grow."""

    name: ClassVar[str]
    default_version_file: ClassVar[str]
    allowed_bumps: ClassVar[tuple[str, ...]] = BUMPS
    pattern: ClassVar[re.Pattern[str]]
    shape: ClassVar[str]

    def parse(self, text: str) -> Version:
        """Parse a version.

        Args:
            text: Version string.

        Returns:
            Its numbers, comparable as a tuple.

        Raises:
            ReleaseError: If it has the wrong shape.
        """
        text = text.strip()
        match = self.pattern.match(text)

        if not match:
            raise ReleaseError(f"version '{text}' must look like {self.shape}")

        return tuple(int(group) for group in match.groups())

    @abstractmethod
    def format(self, version: Version) -> str:
        """Write a version.

        Args:
            version: Numbers from ``parse``.

        Returns:
            The version string.
        """

    def normalize_bump(self, bump: str) -> str:
        """Translate a bump level into one this scheme supports.

        Args:
            bump: ``patch``, ``minor`` or ``major``.

        Returns:
            The level to apply.
        """
        return bump

    def bump(self, current: str, level: str) -> str:
        """Raise a version; higher levels reset the lower parts.

        Args:
            current: Version string.
            level: ``patch``, ``minor`` or ``major``.

        Returns:
            The new version.

        Raises:
            ReleaseError: For an unknown level or an exhausted number.
        """
        version = self.parse(current)

        if level not in BUMPS:
            raise ReleaseError(f"unknown bump '{level}' (expected one of {', '.join(BUMPS)})")

        return self.format(self._raise(version, self.normalize_bump(level)))

    @abstractmethod
    def _raise(self, version: Version, level: str) -> Version:
        """Apply a supported level."""


class SemverScheme(VersionScheme):
    """``X.Y.Z``, used by the tool itself."""

    name = "semver"
    default_version_file = "pyproject.toml"
    pattern = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
    shape = "X.Y.Z"

    def format(self, version: Version) -> str:
        """Write ``X.Y.Z``."""
        return ".".join(str(part) for part in version)

    def _raise(self, version: Version, level: str) -> Version:
        major, minor, patch = version

        return {"major": (major + 1, 0, 0), "minor": (major, minor + 1, 0), "patch": (major, minor, patch + 1)}[level]


class FontScheme(VersionScheme):
    """``MAJOR.MINOR`` with a three-digit minor (Google Fonts convention)."""

    name = "font"
    default_version_file = "sources/font.yaml"
    allowed_bumps = ("minor", "major")
    pattern = re.compile(r"^(\d+)\.(\d{3})$")
    shape = "MAJOR.MINOR with a three-digit minor (e.g. 1.001)"

    def format(self, version: Version) -> str:
        """Write ``MAJOR.MMM``."""
        return f"{version[0]}.{version[1]:03d}"

    def normalize_bump(self, bump: str) -> str:
        """Treat ``patch`` as ``minor``: a font has no patch component."""
        return "minor" if bump == "patch" else bump

    def _raise(self, version: Version, level: str) -> Version:
        major, minor = version

        if level == "major":
            return major + 1, 0

        if minor >= _MAX_FONT_MINOR:
            raise ReleaseError(f"font minor version is exhausted ({_MAX_FONT_MINOR}); use a major bump")

        return major, minor + 1


SCHEMES: dict[str, VersionScheme] = {scheme.name: scheme for scheme in (SemverScheme(), FontScheme())}


def scheme_for(name: str) -> VersionScheme:
    """Look up a scheme.

    Args:
        name: ``semver`` or ``font``.

    Returns:
        The scheme.
    """
    return SCHEMES[name]
