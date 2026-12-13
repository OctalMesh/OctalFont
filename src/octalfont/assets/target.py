"""Output sets declared under ``assets:`` in ``font.yaml``."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, fields

from ..config import FontConfig
from ..errors import ConfigError

_HEX = re.compile(r"#(?:[0-9a-fA-F]{3}){1,2}")
FORMATS = ("svg", "png")
FRAMES = ("fixed", "artboard")


@dataclass
class Target:
    """One output set.

    Attributes:
        name: Key in ``font.yaml``.
        format: ``svg`` or ``png``.
        out: Output directory, relative to the font repository.
        frame: ``fixed`` keeps one canvas for every glyph; ``artboard`` grows to fit the ink.
        padding: Air on each side, as a fraction of the artboard.
        size: PNG canvas side in pixels.
        color: PNG ink colour.
        antialias: Smooth PNG edges.
        theme: SVG colours, ``{light: "#000", dark: "#fff"}``.
        style: Raw SVG CSS that replaces the one generated from ``theme``.
        keep_empty: Also write glyphs without outlines (spaces are always written).
        include: Glyph selectors to render.
        exclude: Glyph selectors to leave out.
    """

    name: str
    format: str
    out: str
    frame: str = "fixed"
    padding: float = 0.0
    size: int = 100
    color: str = "#000000"
    antialias: bool = False
    theme: dict = field(default_factory=dict)
    style: str = ""
    keep_empty: bool = False
    include: list = field(default_factory=lambda: ["*"])
    exclude: list = field(default_factory=lambda: [".notdef"])


def _load(cfg: FontConfig, name: str, raw: dict | None) -> Target:
    where = f"font.yaml: assets.{name}"
    known = {f.name for f in fields(Target)} - {"name"}
    unknown = set(raw or {}) - known

    if unknown:
        raise ConfigError(f"{where}: unknown key(s) {', '.join(sorted(unknown))}")

    if not raw or "format" not in raw or "out" not in raw:
        raise ConfigError(f"{where}: 'format' and 'out' are required")

    target = Target(name=name, **raw)

    if target.format not in FORMATS:
        raise ConfigError(f"{where}.format must be {' or '.join(FORMATS)}")

    if target.frame not in FRAMES:
        raise ConfigError(f"{where}.frame must be {' or '.join(FRAMES)}")

    if not (cfg.root / target.out).resolve().is_relative_to(cfg.root):
        raise ConfigError(f"{where}.out must stay inside the repository")

    if not _HEX.fullmatch(target.color):
        raise ConfigError(f"{where}.color must be a hex colour")

    return target


def load_targets(cfg: FontConfig) -> dict[str, Target]:
    """Validate every configured output set.

    Args:
        cfg: Family configuration.

    Returns:
        Targets by name.

    Raises:
        ConfigError: If a target is malformed.
    """
    return {name: _load(cfg, name, raw) for name, raw in cfg.assets.items()}
