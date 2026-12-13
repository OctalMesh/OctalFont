"""Fill the ``fontinfo`` of a master from the family configuration."""

from __future__ import annotations

import ufoLib2

from .. import gf
from ..config import FontConfig, Master


def set_font_info(ufo: ufoLib2.Font, cfg: FontConfig, master: Master) -> None:
    """Write names, legal strings and metrics into a UFO.

    Args:
        ufo: Font to fill.
        cfg: Family configuration.
        master: The weight being built.
    """
    info, metrics = ufo.info, cfg.metrics
    is_ribbi_weight = master.weight in (gf.REGULAR_WEIGHT, gf.BOLD_WEIGHT)

    info.familyName = cfg.family
    info.styleName = master.style
    info.styleMapFamilyName = cfg.family if is_ribbi_weight else f"{cfg.family} {master.style}"
    info.styleMapStyleName = "bold" if master.weight == gf.BOLD_WEIGHT else "regular"
    info.postscriptFontName = cfg.ps_name(master.style)
    info.versionMajor, info.versionMinor = cfg.version_major_minor
    info.copyright = cfg.copyright
    info.openTypeNameLicense = gf.OFL_LICENSE
    info.openTypeNameLicenseURL = gf.OFL_URL
    info.openTypeNameDesigner = cfg.designer
    info.openTypeNameDesignerURL = cfg.designer_url
    info.openTypeNameManufacturer = cfg.manufacturer
    info.openTypeNameManufacturerURL = cfg.manufacturer_url
    info.openTypeNameDescription = cfg.description
    info.openTypeOS2VendorID = cfg.vendor_id
    info.openTypeOS2WeightClass = master.weight
    info.openTypeOS2Type = []
    info.openTypeOS2Selection = [gf.FS_SELECTION_USE_TYPO_METRICS]
    info.unitsPerEm = metrics.upm
    info.capHeight, info.xHeight = metrics.cap_height, metrics.x_height
    info.ascender, info.descender = metrics.ascender, metrics.descender
    info.openTypeHheaAscender = info.openTypeOS2TypoAscender = metrics.ascender
    info.openTypeHheaDescender = info.openTypeOS2TypoDescender = metrics.descender
    info.openTypeHheaLineGap = info.openTypeOS2TypoLineGap = 0
    info.postscriptUnderlinePosition = metrics.underline_position
    info.postscriptUnderlineThickness = metrics.underline_thickness

    if cfg.is_monospace:
        info.postscriptIsFixedPitch = True
        info.openTypeOS2Panose = list(gf.PANOSE_MONOSPACED)
