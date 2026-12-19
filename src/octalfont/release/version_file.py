"""Read and write the version inside ``pyproject.toml`` or ``font.yaml``."""

from __future__ import annotations

import re
from pathlib import Path

from ..errors import ReleaseError
from .config import ReleaseConfig

# first `version = "..."` inside the [project] table; never reads on into the next table
_TOML = re.compile(r'(?ms)(^\[project\][ \t\r]*$(?:(?!^\[).)*?^version\s*=\s*")([^"]+)(")')
_YAML = re.compile(r'(?m)(^version:\s*["\']?)([^"\'\s#]+)(["\']?)')


class VersionFile:
    """The file that stores the current version."""

    def __init__(self, root: Path, cfg: ReleaseConfig) -> None:
        """Create a handle.

        Args:
            root: Repository root.
            cfg: Release configuration.
        """
        self.name = cfg.version_file
        self.path = root / cfg.version_file
        self.scheme = cfg.scheme
        self.pattern = _TOML if cfg.version_file.endswith(".toml") else _YAML

    def parse(self, text: str) -> str:
        """Extract the version from file content.

        Args:
            text: Content of the file.

        Returns:
            The version string.

        Raises:
            ReleaseError: If there is none.
        """
        match = self.pattern.search(text)

        if not match:
            raise ReleaseError(f"no version found in {self.name}")

        return match.group(2)

    def read(self) -> str:
        """Read and validate the version.

        Returns:
            The version string.
        """
        if not self.path.is_file():
            raise ReleaseError(f"{self.name} not found")

        version = self.parse(self.path.read_text(encoding="utf-8"))
        self.scheme.parse(version)

        return version

    def write(self, version: str) -> None:
        """Replace the version, leaving the rest of the file untouched.

        Args:
            version: New version.
        """
        # Bytes, so CRLF files keep their line endings
        text = self.path.read_bytes().decode("utf-8")
        new, count = self.pattern.subn(lambda m: m.group(1) + version + m.group(3), text, count=1)

        if count != 1:
            raise ReleaseError(f"no version found in {self.name}")

        self.path.write_bytes(new.encode("utf-8"))
