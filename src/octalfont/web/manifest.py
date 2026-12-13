"""``package.json`` and ``metadata.json`` of the npm package."""

from __future__ import annotations

from ..config import FontConfig
from .faces import Face
from .naming import slug
from .subsets import unicode_range

_LICENSE_ID = "OFL-1.1"


def package_json(cfg: FontConfig, name: str, version: str, subsets: list[str]) -> dict:
    """Describe the package; ``npm.package`` in ``font.yaml`` adds or overrides fields.

    Args:
        cfg: Family configuration.
        name: npm package name.
        version: npm package version.
        subsets: Shipped subsets.

    Returns:
        The JSON object.
    """
    brand = cfg.family.split()[0].lower()

    return {
        "name": name,
        "version": version,
        "description": cfg.description or f"{cfg.family} web font",
        "license": _LICENSE_ID,
        "author": {"name": cfg.designer, **({"url": cfg.designer_url} if cfg.designer_url else {})},
        "homepage": cfg.repository,
        "repository": {"type": "git", "url": f"git+{cfg.repository}.git"},
        "bugs": {"url": f"{cfg.repository}/issues"},
        "keywords": ["font", "fonts", "woff2", "self-hosted", "typography", brand, slug(cfg), *subsets],
        "sideEffects": ["*.css"],
        "style": "index.css",
        "exports": {
            ".": "./index.css",
            "./*.css": "./*.css",
            "./files/*": "./files/*",
            "./metadata.json": "./metadata.json",
            "./package.json": "./package.json",
        },
        "files": ["*.css", "files/", "metadata.json", "OFL.txt", "AUTHORS.txt", "CONTRIBUTORS.txt", "README.md"],
        "publishConfig": {"access": "public", "provenance": True},
        **(cfg.npm.get("package", {}) or {}),
    }


def metadata_json(cfg: FontConfig, version: str, default: Face, faces: list[Face], subsets: dict) -> dict:
    """Summarise the package for tools.

    Args:
        cfg: Family configuration.
        version: npm package version.
        default: Face served by ``index.css``.
        faces: Shipped faces.
        subsets: Characters per subset.

    Returns:
        The JSON object.
    """
    return {
        "family": cfg.family,
        "fontVersion": cfg.version,
        "packageVersion": version,
        "license": _LICENSE_ID,
        "defaultFace": default.key,
        "faces": [
            {"key": f.key, "weight": f.weight_css, "style": "italic" if f.italic else "normal", "variable": f.variable}
            for f in faces
        ],
        "subsets": {name: unicode_range(codepoints) for name, codepoints in subsets.items()},
    }
