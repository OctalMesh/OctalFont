"""Remember generated files so that stale ones can be removed safely."""

from __future__ import annotations

import json
from pathlib import Path

MANIFEST = ".assets-manifest.json"


def clean_stale(directory: Path, written: list[str]) -> None:
    """Delete files a previous run generated and this one did not.

    Hand-made files are never touched.

    Args:
        directory: Output directory of a target.
        written: Relative paths written by this run.
    """
    manifest = directory / MANIFEST
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else []

    for relative in set(old) - set(written):
        stale = (directory / relative).resolve()

        if stale.is_relative_to(directory.resolve()):
            stale.unlink(missing_ok=True)

    manifest.write_text(json.dumps(sorted(written), indent=2) + "\n", encoding="utf-8", newline="\n")
