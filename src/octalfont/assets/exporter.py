"""Render the configured output sets of a family."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import ufoLib2

from ..config import FontConfig, Master
from ..errors import ConfigError
from ..glyphs import glyph_info, matches
from ..sources import MasterBuilder
from .framing import frame_for
from .groups import group_of
from .manifest import clean_stale
from .outline import outline
from .renderers import RENDERERS
from .target import Target, load_targets


@dataclass
class TargetReport:
    """What was rendered for one output set.

    Attributes:
        written: Relative paths of the files.
        shifted: Glyphs moved into the padding.
        scaled: Glyphs scaled down to fit.
        empty: Glyphs skipped for lack of an outline.
    """

    written: list[str] = field(default_factory=list)
    shifted: list[str] = field(default_factory=list)
    scaled: list[str] = field(default_factory=list)
    empty: list[str] = field(default_factory=list)


def _is_space(name: str) -> bool:
    codepoint = glyph_info(name).unicode

    return codepoint is not None and unicodedata.category(chr(codepoint)) == "Zs"


class AssetExporter:
    """Builds every master once and renders all selected targets from it."""

    def __init__(self, cfg: FontConfig, only: list[str] | None = None) -> None:
        """Create an exporter.

        Args:
            cfg: Family configuration.
            only: Names of the targets to render; all by default.

        Raises:
            ConfigError: If nothing is configured or a name is unknown.
        """
        targets = load_targets(cfg)

        if not targets:
            raise ConfigError("font.yaml: no 'assets' targets configured")

        unknown = [name for name in only or [] if name not in targets]

        if unknown:
            raise ConfigError(f"unknown asset target(s): {', '.join(unknown)} (have: {', '.join(targets)})")

        self.cfg = cfg
        self.targets = {n: t for n, t in targets.items() if not only or n in only}

    def export(self) -> dict[str, TargetReport]:
        """Write the files and remove stale ones.

        Returns:
            A report per target.
        """
        reports = {name: TargetReport() for name in self.targets}
        builder = MasterBuilder(self.cfg)

        for master in self.cfg.masters:
            self._export_master(master, builder.build(master).ufo, reports)

        for name, target in self.targets.items():
            directory = self.cfg.root / target.out
            directory.mkdir(parents=True, exist_ok=True)
            clean_stale(directory, reports[name].written)

        return reports

    def _export_master(self, master: Master, ufo: ufoLib2.Font, reports: dict[str, TargetReport]) -> None:
        svg_dir = self.cfg.sources / master.svg
        folders = {p.stem: p.parent.name for p in svg_dir.rglob("*.svg") if p.parent != svg_dir}
        style = master.style.replace(" ", "") if len(self.cfg.masters) > 1 else ""
        paths = {name: outline(ufo, name) for name in ufo.keys()}  # noqa: SIM118 - Font iterates glyphs, not names

        for target_name, target in self.targets.items():
            for name in ufo.lib["public.glyphOrder"]:
                if matches(name, target.include) and not matches(name, target.exclude):
                    relative = Path(style) / group_of(name, folders) / f"{name}.{target.format}"
                    self._export_glyph(target, name, paths[name], ufo[name].width, relative, reports[target_name])

    def _export_glyph(
        self, target: Target, name: str, path, advance: float, relative: Path, report: TargetReport
    ) -> None:
        if path is None and not target.keep_empty and not _is_space(name):
            report.empty.append(name)
            return

        frame = frame_for(self.cfg, target, advance, None if path is None else path.bounds)

        if frame.adjusted == "shifted":
            report.shifted.append(name)
        elif frame.adjusted == "scaled":
            report.scaled.append(name)

        destination = self.cfg.root / target.out / relative
        destination.parent.mkdir(parents=True, exist_ok=True)

        # one font unit = cap height / artboard, so viewBoxes match the sources
        unit = self.cfg.metrics.cap_height / self.cfg.svg.artboard
        RENDERERS[target.format](target, unit).write(path, frame, destination)
        report.written.append(relative.as_posix())
