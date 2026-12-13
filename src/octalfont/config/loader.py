"""Read and validate ``font.yaml``."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from .. import gf
from ..errors import ConfigError
from .model import FontConfig, Master, Metrics, Notdef, Spacing, SvgSettings
from .naming import validate_family_name

_VERSION = re.compile(r"\d+\.\d{3}")
_MAX_CODEPOINT = 0x10FFFF


def _require(data: dict, key: str) -> Any:
    if key not in data or data[key] in (None, ""):
        raise ConfigError(f"font.yaml: missing required key '{key}'")

    return data[key]


def _codepoints(raw: dict) -> dict[str, list[int]]:
    out: dict[str, list[int]] = {}
    seen: dict[int, str] = {}

    for name, value in raw.items():
        values = value if isinstance(value, list) else [value]

        for codepoint in values:
            if not isinstance(codepoint, int) or not 0 <= codepoint <= _MAX_CODEPOINT:
                raise ConfigError(f"font.yaml: codepoints.{name}: expected a number such as 0xE000")

            if codepoint in seen:
                raise ConfigError(
                    f"font.yaml: codepoints: U+{codepoint:04X} is used by both {seen[codepoint]} and {name}"
                )

            seen[codepoint] = name

        out[name] = values

    return out


def _masters(raw: list | None) -> list[Master]:
    if not raw:
        return [Master(style="Regular", weight=gf.REGULAR_WEIGHT, svg="svg")]

    return [Master(**master) for master in raw]


def _validate(cfg: FontConfig) -> None:
    problems = validate_family_name(cfg.family, [m.style for m in cfg.masters])

    if not _VERSION.fullmatch(cfg.version):
        problems.append(f"version '{cfg.version}' must look like MAJOR.MINOR with 3 digits, e.g. 1.000")

    if len(cfg.vendor_id) != gf.VENDOR_ID_LENGTH or not cfg.vendor_id.isascii():
        problems.append(f"vendor_id must be exactly {gf.VENDOR_ID_LENGTH} ASCII characters")

    if problems:
        raise ConfigError("font.yaml invalid:\n  - " + "\n  - ".join(problems))


def load_config(path: str | Path) -> FontConfig:
    """Load the configuration of a font project.

    Args:
        path: ``font.yaml`` itself or the repository root.

    Returns:
        The validated configuration.

    Raises:
        ConfigError: If the file is missing or breaks a rule.
    """
    path = Path(path).resolve()

    if path.is_dir():
        path = path / "sources" / "font.yaml"

    if not path.is_file():
        raise ConfigError(f"font.yaml not found: {path}")

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    glyphsets = data.get("glyphsets", {}) or {}

    cfg = FontConfig(
        root=path.parent.parent,
        sources=path.parent,
        family=_require(data, "family"),
        version=str(_require(data, "version")),
        copyright_year=int(_require(data, "copyright_year")),
        repository=_require(data, "repository"),
        vendor_id=str(_require(data, "vendor_id")),
        designer=_require(data, "designer"),
        designer_url=data.get("designer_url", ""),
        manufacturer=data.get("manufacturer", ""),
        manufacturer_url=data.get("manufacturer_url", ""),
        description=data.get("description", ""),
        masters=_masters(data.get("masters")),
        metrics=Metrics(**(data.get("metrics") or {})),
        spacing=Spacing(**(data.get("spacing") or {})),
        notdef=Notdef(**(data.get("notdef") or {})),
        svg=SvgSettings(**(data.get("svg") or {})),
        required_glyphsets=glyphsets.get("required", ["GF_Latin_Core"]),
        optional_glyphsets=glyphsets.get("optional", []),
        scripts=data.get("scripts", ["Latn"]),
        build=data.get("build", {}) or {},
        composites_file=data.get("composites", "composites.yaml"),
        features_file=data.get("features", "features.fea"),
        npm=data.get("npm", {}) or {},
        assets=data.get("assets", {}) or {},
        codepoints=_codepoints(data.get("codepoints") or {}),
    )

    _validate(cfg)

    return cfg
