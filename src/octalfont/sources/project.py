"""Generate all derived sources of a family."""

from __future__ import annotations

import shutil
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import ufoLib2

from ..composites import CompositeConfig
from ..config import FontConfig
from .designspace import ufo_path, write_designspace, write_gftools_config
from .master import MasterBuilder, MasterResult

__all__ = ["SourceBuilder", "SourcesResult", "font_extremes", "ufo_path"]


@dataclass
class SourcesResult:
    """Everything a source build produced.

    Attributes:
        masters: Built masters by style name.
        designspace: Written designspace.
        config: Written gftools config.
    """

    masters: dict[str, MasterResult]
    designspace: Path
    config: Path


def font_extremes(ufos: Iterable[ufoLib2.Font]) -> tuple[int, int]:
    """Find the family-wide vertical extremes (GF win metrics).

    Args:
        ufos: Every master.

    Returns:
        ``(yMax, yMin)`` over every glyph, including zero.
    """
    ymax, ymin = 0.0, 0.0

    for ufo in ufos:
        layer = ufo.layers.defaultLayer

        for glyph in ufo:
            box = glyph.getBounds(layer)

            if box:
                ymin, ymax = min(ymin, box[1]), max(ymax, box[3])

    return round(ymax), round(ymin)


class SourceBuilder:
    """SVG drawings -> UFOs, designspace and gftools config."""

    def __init__(self, cfg: FontConfig) -> None:
        """Create a builder.

        Args:
            cfg: Family configuration.
        """
        self.cfg = cfg
        self.composites = CompositeConfig.load(cfg.sources / cfg.composites_file)

    def build_masters(self) -> dict[str, MasterResult]:
        """Build every master in memory, with family-wide metrics, writing nothing.

        Returns:
            The built masters by style name.
        """
        builder = MasterBuilder(self.cfg, self.composites)
        masters = {m.style: builder.build(m) for m in self.cfg.masters}

        self._set_win_metrics([result.ufo for result in masters.values()])

        return masters

    def build(self) -> SourcesResult:
        """Build every master and write all generated files.

        Returns:
            The masters and the written paths.
        """
        masters = self.build_masters()

        for style, result in masters.items():
            self._save(result.ufo, ufo_path(self.cfg, style))

        designspace = write_designspace(self.cfg)

        return SourcesResult(masters, designspace, write_gftools_config(self.cfg, designspace))

    def _set_win_metrics(self, ufos: list[ufoLib2.Font]) -> None:
        ymax, ymin = font_extremes(ufos)

        for ufo in ufos:
            ufo.info.openTypeOS2WinAscent = max(ymax, self.cfg.metrics.ascender)
            ufo.info.openTypeOS2WinDescent = abs(min(ymin, self.cfg.metrics.descender))

    def _save(self, ufo: ufoLib2.Font, path: Path) -> None:
        if path.exists():
            shutil.rmtree(path)

        path.parent.mkdir(parents=True, exist_ok=True)
        ufo.save(path, overwrite=True)
