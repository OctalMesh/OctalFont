"""Glyph-set coverage."""

from __future__ import annotations

from .base import Check, CheckContext, Finding, Level

# How many unencoded glyph names a finding lists before ending with "..."
_SHOWN_NAMES = 8


class CoverageCheck(Check):
    """How much of each targeted glyph set is drawn."""

    def __init__(self) -> None:
        """Create the check with an empty list of missing glyphs."""
        self.missing: dict[str, list[str]] = {}

    def run(self, context: CheckContext) -> list[Finding]:
        """Count glyphs per set and remember the missing names.

        Args:
            context: Project under test.

        Returns:
            One finding per glyph set; a gap in a required set fails.
        """
        cfg = context.cfg
        have = {u for glyph in context.ufo for u in glyph.unicodes}
        names = {glyph.name for glyph in context.ufo}
        targets = [(name, "required") for name in cfg.required_glyphsets]
        targets += [(name, "optional") for name in cfg.optional_glyphsets]
        findings: list[Finding] = []

        for name, kind in targets:
            wanted = set(cfg.glyphset_repository.unicodes(name))
            gone = sorted(wanted - have)
            self.missing[name] = [cfg.glyphset_repository.name_for(u, name) for u in gone]

            level = Level.PASS if not gone else Level.FAIL if kind == "required" else Level.WARN
            suffix = f", {len(gone)} missing" if gone else ""
            findings.append(Finding(level, f"{name} ({kind}): {len(wanted) - len(gone)}/{len(wanted)} glyphs{suffix}"))

            absent = [n for n in cfg.glyphset_repository.unencoded(name) if n not in names]

            if absent:
                shown = ", ".join(absent[:_SHOWN_NAMES]) + (", ..." if len(absent) > _SHOWN_NAMES else "")
                findings.append(Finding(Level.WARN, f"{name}: {len(absent)} unencoded glyph(s) not drawn: {shown}"))

        return findings
