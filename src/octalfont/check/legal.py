"""Licence and authorship files."""

from __future__ import annotations

from pathlib import Path

from ..legal_files import AUTHORS_FILE, CONTRIBUTORS_FILE, LICENSE_FILE
from .base import Check, CheckContext, Finding, Level

_REQUIREMENTS_FILE = "requirements.txt"


def _has_entries(path: Path) -> bool:
    """Tell whether a name list has a line that is not blank or a comment."""
    lines = path.read_text(encoding="utf-8").splitlines()

    return any(line.strip() and not line.lstrip().startswith("#") for line in lines)


class LegalCheck(Check):
    """OFL, AUTHORS, CONTRIBUTORS and the pinned tooling requirement."""

    def run(self, context: CheckContext) -> list[Finding]:
        """Check the files in the repository root.

        Args:
            context: Project under test.

        Returns:
            One warning per problem, or a single pass.
        """
        cfg = context.cfg
        problems: list[str] = []
        license_path = cfg.root / LICENSE_FILE

        if not license_path.is_file():
            problems.append(f"{LICENSE_FILE} is missing")
        else:
            text = license_path.read_text(encoding="utf-8")

            first_line = next(iter(text.splitlines()), "").strip()

            if first_line != cfg.copyright:
                problems.append(f"{LICENSE_FILE} line 1 must equal the copyright string:\n    {cfg.copyright}")

            if "Reserved Font Name" in text.split("PREAMBLE", 1)[0]:
                problems.append(f"{LICENSE_FILE} declares a Reserved Font Name; GF does not accept RFNs")

        if not (cfg.root / AUTHORS_FILE).is_file():
            problems.append(f"{AUTHORS_FILE} is missing")

        contributors = cfg.root / CONTRIBUTORS_FILE

        if contributors.is_file() and not _has_entries(contributors):
            problems.append(f"{CONTRIBUTORS_FILE} has no contributors; delete it until there are some")

        if not (cfg.root / _REQUIREMENTS_FILE).is_file():
            problems.append(f"{_REQUIREMENTS_FILE} is missing")

        return [Finding(Level.WARN, p) for p in problems] or [Finding(Level.PASS, "legal files present and consistent")]
