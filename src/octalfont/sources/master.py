"""Build one master UFO from its SVG folder."""

from __future__ import annotations

from dataclasses import dataclass

import ufoLib2

from ..composites import CompositeConfig, CompositeReport, build_composites, write_anchors
from ..config import FontConfig, Master
from .font_info import set_font_info
from .importer import SvgImporter
from .lib import glyph_order, open_type_categories, production_names
from .notdef import ensure_notdef

_DEFAULT_FEATURES = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
_NOTDEF_WARNING = ".notdef was empty or missing; generated a default box (draw sources/svg/.../.notdef.svg to replace)"


@dataclass
class MasterResult:
    """A built master.

    Attributes:
        ufo: The font.
        report: What the composite engine did.
        warnings: Problems worth showing to the designer.
    """

    ufo: ufoLib2.Font
    report: CompositeReport
    warnings: list[str]


class MasterBuilder:
    """Runs the steps that turn drawings into a compilable UFO."""

    def __init__(self, cfg: FontConfig, composites: CompositeConfig | None = None) -> None:
        """Create a builder.

        Args:
            cfg: Family configuration.
            composites: Composite settings; read from the project by default.
        """
        self.cfg = cfg
        self.composites = composites or CompositeConfig.load(cfg.sources / cfg.composites_file)
        self.importer = SvgImporter(cfg)

    def build(self, master: Master) -> MasterResult:
        """Build one master.

        Args:
            master: The weight to build.

        Returns:
            The font with its report and warnings.
        """
        ufo = ufoLib2.Font()
        set_font_info(ufo, self.cfg, master)
        warnings = self.importer.import_dir(ufo, self.cfg.sources / master.svg)

        if ensure_notdef(ufo, self.cfg):
            warnings.append(_NOTDEF_WARNING)

        report = self._add_composites(ufo)

        write_anchors(ufo, self.composites)
        self._finish(ufo)

        return MasterResult(ufo, report, warnings)

    def _add_composites(self, ufo: ufoLib2.Font) -> CompositeReport:
        sets = self.cfg.glyphset_repository
        targets = sorted({cp for name in self.cfg.glyphsets for cp in sets.unicodes(name)})

        return build_composites(ufo, self.composites, targets, self.cfg.glyphsets, sets)

    def _finish(self, ufo: ufoLib2.Font) -> None:
        ufo.lib["public.glyphOrder"] = glyph_order(ufo)
        ufo.lib["public.openTypeCategories"] = open_type_categories(ufo)
        ufo.lib["public.postscriptNames"] = production_names(ufo)
        ufo.lib["com.github.googlei18n.ufo2ft.useProductionNames"] = True

        features = self.cfg.sources / self.cfg.features_file
        ufo.features.text = features.read_text(encoding="utf-8") if features.is_file() else _DEFAULT_FEATURES
