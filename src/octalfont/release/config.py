"""``.changeset/config.json``."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from ..errors import ReleaseError
from .versions import SCHEMES, VersionScheme, scheme_for

CHANGESET_DIR = ".changeset"
CONFIG_NAME = "config.json"


@dataclass
class ReleaseConfig:
    """How a repository is released.

    Attributes:
        name: Changelog heading and changeset key.
        scheme_name: ``semver`` or ``font``.
        version_file: File holding the version.
        base_branch: Branch pull requests target.
        release_branch: Branch of released code.
        tag_prefix: Prefix of release tags.
        changelog: Changelog file.
        paths: Globs whose changes require a changeset.
    """

    name: str
    scheme_name: str = "semver"
    version_file: str = "pyproject.toml"
    base_branch: str = "dev"
    release_branch: str = "release"
    tag_prefix: str = "v"
    changelog: str = "CHANGELOG.md"
    paths: list[str] = field(default_factory=list)

    @property
    def scheme(self) -> VersionScheme:
        """The version scheme."""
        return scheme_for(self.scheme_name)

    @classmethod
    def load(cls, root: Path) -> ReleaseConfig:
        """Read the configuration of a repository.

        Args:
            root: Repository root.

        Returns:
            The configuration.

        Raises:
            ReleaseError: If it is missing or invalid.
        """
        where = f"{CHANGESET_DIR}/{CONFIG_NAME}"
        path = root / CHANGESET_DIR / CONFIG_NAME

        if not path.is_file():
            raise ReleaseError(f"{where} not found in {root}")

        data = json.loads(path.read_text(encoding="utf-8"))

        if "name" not in data:
            raise ReleaseError(f"{where}: missing required key 'name'")

        scheme = data.get("scheme", "semver")

        if scheme not in SCHEMES:
            raise ReleaseError(f"{where}: scheme must be 'semver' or 'font'")

        keys = {
            "version_file": "versionFile",
            "base_branch": "baseBranch",
            "release_branch": "releaseBranch",
            "tag_prefix": "tagPrefix",
            "changelog": "changelog",
        }
        values = {attribute: data[key] for attribute, key in keys.items() if key in data}
        values.setdefault("version_file", scheme_for(scheme).default_version_file)

        return cls(name=data["name"], scheme_name=scheme, paths=list(data.get("paths", [])), **values)
