"""Settings of the composite engine (``composites.yaml``)."""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any

import yaml


@dataclass
class CompositeConfig:
    """Placement settings; all distances are in font units.

    Attributes:
        gap: Space between the base and the first mark.
        stack_gap: Space between stacked marks.
        auto: Derive composites from Unicode decompositions.
        marks: Per-mark defaults (``gap``, ``side``, ``anchor_x``).
        overrides: Per resulting glyph and mark (``dx``, ``dy``, ``gap``, ``side``).
        anchors: Explicit ``top`` / ``bottom`` anchors of base glyphs.
        exclude: Glyphs that are never built automatically.
        glyphs: Manual recipes with ``base`` and ``marks``.
    """

    gap: float = 40
    stack_gap: float = 20
    auto: bool = True
    marks: dict[str, dict[str, Any]] = field(default_factory=dict)
    overrides: dict[str, dict[str, dict[str, Any]]] = field(default_factory=dict)
    anchors: dict[str, dict[str, list[float]]] = field(default_factory=dict)
    exclude: set[str] = field(default_factory=set)
    glyphs: dict[str, dict[str, Any]] = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> CompositeConfig:
        """Read ``composites.yaml``.

        Args:
            path: The file; a missing one means all defaults.

        Returns:
            The settings.
        """
        if not path.is_file():
            return cls()

        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        known = {f.name for f in fields(cls)}
        values = {key: value for key, value in data.items() if key in known and value is not None}

        if "exclude" in values:
            values["exclude"] = set(values["exclude"])

        return cls(**values)
