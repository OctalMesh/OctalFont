"""Assemble the npm package directory."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .. import gf
from ..config import FontConfig
from ..errors import WebError
from ..legal_files import LEGAL_FILES, LICENSE_FILE
from .css import font_face, stylesheet
from .faces import Face, cmap_of, find_faces, write_woff2
from .manifest import metadata_json, package_json
from .naming import npm_version, package_name, slug
from .readme import readme
from .subsets import subset_codepoints


def _default_face(faces: list[Face]) -> Face:
    """Prefer the upright variable font, then the upright Regular."""
    variable = next((f for f in faces if f.variable and not f.italic), None)
    regular = next((f for f in faces if not f.italic and f.weight[0] == gf.REGULAR_WEIGHT), None)

    return variable or regular or faces[0]


def _write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


class PackageBuilder:
    """Builds the npm package of one family from its built fonts."""

    def __init__(self, cfg: FontConfig, out_dir: Path) -> None:
        """Validate names and read the fonts.

        Args:
            cfg: Family configuration.
            out_dir: Parent directory of the package.

        Raises:
            WebError: If the name is invalid or no fonts exist.
        """
        self.cfg = cfg
        self.name = package_name(cfg)
        self.version = npm_version(cfg.version)
        self.faces = find_faces(cfg)
        self.stem = slug(cfg)
        self.target = out_dir / self.stem

    def build(self) -> Path:
        """Write the package, replacing an earlier one.

        Returns:
            The package directory.

        Raises:
            WebError: If nothing can be shipped or the licence is missing.
        """
        if self.target.exists():
            shutil.rmtree(self.target)

        (self.target / "files").mkdir(parents=True)

        available = set().union(*(cmap_of(f.path) for f in self.faces))
        subsets = subset_codepoints(self.cfg, available)

        if not subsets:
            raise WebError("none of the glyph sets of font.yaml is present in the built fonts")

        default = _default_face(self.faces)

        for file_name, rules in self._stylesheets(subsets, default).items():
            _write_text(self.target / file_name, stylesheet(self.cfg, file_name, rules))

        self._write_manifests(subsets, default)
        self._copy_legal_files()

        return self.target

    def _stylesheets(self, subsets: dict[str, set[int]], default: Face) -> dict[str, list[str]]:
        """Write the WOFF2 files and return the rules of every CSS file."""
        files: dict[str, list[str]] = {}

        for face in self.faces:
            rules = []
            characters = cmap_of(face.path)

            for subset, codepoints in subsets.items():
                present = codepoints & characters

                if not present:
                    continue

                woff2 = self.target / "files" / f"{self.stem}-{subset}-{face.file_tag}.woff2"
                write_woff2(face.path, woff2, present)

                rule = font_face(self.cfg, face, subset, present, self.stem)
                rules.append(rule)
                files[f"{subset}-{face.key}.css"] = [rule]

            files[f"{face.key}.css"] = rules

        files["index.css"] = files[f"{default.key}.css"]

        for subset in subsets:
            key = f"{subset}-{default.key}.css"

            if key in files:
                files[f"{subset}.css"] = files[key]

        return files

    def _write_manifests(self, subsets: dict[str, set[int]], default: Face) -> None:
        package = package_json(self.cfg, self.name, self.version, list(subsets))
        metadata = metadata_json(self.cfg, self.version, default, self.faces, subsets)

        _write_text(self.target / "package.json", json.dumps(package, indent=2, ensure_ascii=False) + "\n")
        _write_text(self.target / "metadata.json", json.dumps(metadata, indent=2) + "\n")
        _write_text(self.target / "README.md", readme(self.cfg, self.name, self.version, self.faces, list(subsets)))

    def _copy_legal_files(self) -> None:
        for name in LEGAL_FILES:
            if (self.cfg.root / name).is_file():
                shutil.copy2(self.cfg.root / name, self.target / name)

        if not (self.target / LICENSE_FILE).is_file():
            raise WebError(f"{LICENSE_FILE} is missing: the license must travel with the font files")


def build_package(cfg: FontConfig, out_dir: Path) -> Path:
    """Write the npm package of a family.

    Args:
        cfg: Family configuration.
        out_dir: Parent directory.

    Returns:
        ``<out_dir>/<slug>``.
    """
    return PackageBuilder(cfg, out_dir).build()
