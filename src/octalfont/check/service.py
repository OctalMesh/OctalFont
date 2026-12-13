"""Run every check of a project."""

from __future__ import annotations

from dataclasses import dataclass

import ufoLib2

from .. import gf
from ..config import FontConfig
from ..sources import SourceBuilder, ufo_path
from .base import CheckContext, Finding, Level
from .coverage import CoverageCheck
from .legal import LegalCheck
from .metrics import MetricsCheck


@dataclass
class CheckReport:
    """Outcome of all checks.

    Attributes:
        findings: Every result line.
        missing: Missing glyph names per glyph set.
    """

    findings: list[Finding]
    missing: dict[str, list[str]]

    @property
    def failed(self) -> bool:
        """Whether any finding is a failure."""
        return any(f.level is Level.FAIL for f in self.findings)


def _default_ufo(cfg: FontConfig, rebuild: bool) -> ufoLib2.Font:
    master = next((m for m in cfg.masters if m.weight == gf.REGULAR_WEIGHT), cfg.masters[0])
    path = ufo_path(cfg, master.style)

    if rebuild or not path.exists():
        return SourceBuilder(cfg).build().masters[master.style].ufo

    return ufoLib2.Font.open(path)


def run_checks(cfg: FontConfig, rebuild: bool = False) -> CheckReport:
    """Check the default master of a family.

    Args:
        cfg: Family configuration.
        rebuild: Regenerate the sources first instead of reading the UFO.

    Returns:
        The findings and missing glyphs.
    """
    context = CheckContext(cfg, _default_ufo(cfg, rebuild))
    coverage = CoverageCheck()
    findings = [f for check in (LegalCheck(), MetricsCheck(), coverage) for f in check.run(context)]

    return CheckReport(findings, coverage.missing)
