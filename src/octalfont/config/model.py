"""Typed model of ``font.yaml``.

``font.yaml`` is the single source of truth for a family: names, version,
legal strings, metrics, spacing and glyph-set targets. Everything else
(UFO info, designspace, gftools ``config.yaml``) is generated from it.

The defaults below are only starting values; every family can override them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from typing import Any

from ..errors import ConfigError
from ..glyphs import GlyphSets, matches

MONOSPACE = "monospace"

# Where the extra height of a tall artboard goes, as the share added above the baseline
OVERFLOW_SHARE = {"up": 1.0, "center": 0.5, "down": 0.0}
# Illustrator writes heights such as 1000.021; ignore differences up to this many units
ARTBOARD_TOLERANCE = 1.0


@dataclass
class Master:
    """One drawn weight of the family.

    Attributes:
        style: Style name, e.g. ``Regular``.
        weight: CSS / OS/2 weight class.
        svg: Directory with the glyph SVGs, relative to ``sources/``.
    """

    style: str
    weight: int
    svg: str


@dataclass
class Metrics:
    """Vertical metrics in font units."""

    upm: int = 1000
    cap_height: int = 700
    x_height: int = 560
    ascender: int = 1000
    descender: int = -300
    underline_position: int = -100
    underline_thickness: int = 50


@dataclass
class Spacing:
    """How advance widths are derived.

    Attributes:
        mode: ``monospace`` or ``proportional``.
        advance: Advance width of a monospaced glyph.
        lsb: Left side bearing of a proportional glyph.
        rsb: Right side bearing of a proportional glyph.
        zero_width_marks: Give combining marks an advance of zero.
    """

    mode: str = MONOSPACE
    advance: int = 850
    lsb: int = 75
    rsb: int = 75
    zero_width_marks: bool = True


@dataclass
class Notdef:
    """Shape of the fallback ``.notdef`` box drawn when no SVG supplies one.

    Attributes:
        advance: Advance width in a proportional family (monospace uses its own).
        side_margin: Empty space on each side, as a fraction of the advance.
        stroke: Line thickness, as a fraction of the cap height.
    """

    advance: int = 600
    side_margin: float = 0.1
    stroke: float = 1 / 7


@dataclass
class SvgSettings:
    """How SVG artboards map onto the baseline.

    Attributes:
        artboard: Artboard side; ``y=0`` is cap height, ``y=artboard`` the baseline.
        overflow: Which way a taller artboard grows. ``default`` is ``up``,
            ``down`` or ``center``; the ``up`` / ``down`` / ``center`` keys list
            glyph selectors.
    """

    artboard: float = 1000.0
    overflow: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Reject unknown overflow keys and modes."""
        unknown = set(self.overflow) - {"default", *OVERFLOW_SHARE}

        if unknown or self.overflow.get("default", "down") not in OVERFLOW_SHARE:
            raise ConfigError("font.yaml: svg.overflow takes default (up|down|center) and up/down/center lists")

    def baseline(self, name: str, height: float) -> float:
        """Locate the baseline on an artboard.

        Args:
            name: Glyph name, matched against the overflow selectors.
            height: Height of this glyph's artboard.

        Returns:
            The ``y`` of the baseline in SVG units.
        """
        extra = height - self.artboard

        if extra <= ARTBOARD_TOLERANCE:
            return self.artboard

        # exact glyph names win over globs and Unicode categories
        mode = next((m for m in OVERFLOW_SHARE if name in self.overflow.get(m, [])), None)
        mode = mode or next((m for m in OVERFLOW_SHARE if matches(name, self.overflow.get(m, []))), None)
        mode = mode or self.overflow.get("default", "down")

        return self.artboard + extra * OVERFLOW_SHARE[mode]


@dataclass
class FontConfig:
    """Everything ``font.yaml`` says about a family.

    Attributes:
        root: Font repository root.
        sources: The ``sources/`` directory.
        build: Extra gftools-builder options.
        npm: Overrides for ``octalfont npm``.
        assets: Output sets of ``octalfont assets``.
        codepoints: Custom glyphs: name to code points.
    """

    root: Path
    sources: Path
    family: str
    version: str
    copyright_year: int
    repository: str
    vendor_id: str
    designer: str
    designer_url: str
    manufacturer: str
    manufacturer_url: str
    description: str = ""
    masters: list[Master] = field(default_factory=list)
    metrics: Metrics = field(default_factory=Metrics)
    spacing: Spacing = field(default_factory=Spacing)
    notdef: Notdef = field(default_factory=Notdef)
    svg: SvgSettings = field(default_factory=SvgSettings)
    required_glyphsets: list[str] = field(default_factory=lambda: ["GF_Latin_Core"])
    optional_glyphsets: list[str] = field(default_factory=list)
    scripts: list[str] = field(default_factory=lambda: ["Latn"])
    build: dict[str, Any] = field(default_factory=dict)
    composites_file: str = "composites.yaml"
    features_file: str = "features.fea"
    npm: dict[str, Any] = field(default_factory=dict)
    assets: dict[str, Any] = field(default_factory=dict)
    codepoints: dict[str, list[int]] = field(default_factory=dict)

    @property
    def copyright(self) -> str:
        """The copyright string required by Google Fonts."""
        return f"Copyright {self.copyright_year} The {self.family} Project Authors ({self.repository})"

    @property
    def file_stem(self) -> str:
        """Family name without spaces: ``Octal Titan`` -> ``OctalTitan``."""
        return self.family.replace(" ", "")

    @property
    def version_major_minor(self) -> tuple[int, int]:
        """The version split into its two numbers."""
        major, minor = self.version.split(".")
        return int(major), int(minor)

    @property
    def is_monospace(self) -> bool:
        """Whether every glyph shares one advance width."""
        return self.spacing.mode == MONOSPACE

    @property
    def glyphsets(self) -> list[str]:
        """Required and optional glyph sets."""
        return [*self.required_glyphsets, *self.optional_glyphsets]

    @cached_property
    def glyphset_repository(self) -> GlyphSets:
        """Glyph sets, including the project's own overrides."""
        return GlyphSets(self.sources / "glyphsets")

    def ps_name(self, style: str) -> str:
        """Build the PostScript name of a style.

        Args:
            style: Style name.

        Returns:
            E.g. ``OctalTitan-Regular``.
        """
        return f"{self.file_stem}-{style.replace(' ', '')}"
