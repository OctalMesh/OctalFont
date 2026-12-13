"""Archive a built font repository for a GitHub Release (Google Fonts upstream layout)."""

from __future__ import annotations

import os
import time
import zipfile
from pathlib import Path

from ..config import FontConfig
from ..legal_files import LEGAL_FILES

# Earliest timestamp the ZIP format can store (1980-01-01)
_ZIP_EPOCH = 315532800
_FILE_MODE = 0o644
_ARCHIVED_FILES = (*LEGAL_FILES, "README.md")


def make_archive(cfg: FontConfig, out_dir: Path) -> Path:
    """Write ``<Family>-v<version>.zip`` in the Google Fonts upstream layout.

    The archive is deterministic: entries are sorted and carry the timestamp
    ``SOURCE_DATE_EPOCH`` (or 1980-01-01), so rebuilding gives identical bytes.

    Args:
        cfg: Family configuration.
        out_dir: Directory for the archive.

    Returns:
        Path of the archive.

    Raises:
        FileNotFoundError: If no fonts have been built.
    """
    fonts = cfg.root / "fonts"

    if not any(fonts.rglob("*.ttf")):
        raise FileNotFoundError(f"no built fonts in {fonts}; run `octalfont build` first")

    out_dir.mkdir(parents=True, exist_ok=True)

    stem = f"{cfg.file_stem}-v{cfg.version}"
    target = out_dir / f"{stem}.zip"

    epoch = int(os.environ.get("SOURCE_DATE_EPOCH", _ZIP_EPOCH))
    stamp = time.gmtime(max(epoch, _ZIP_EPOCH))[:6]

    entries: list[tuple[Path, str]] = [
        (p, f"{stem}/fonts/{p.relative_to(fonts).as_posix()}") for p in sorted(fonts.rglob("*")) if p.is_file()
    ]
    entries += [(cfg.root / name, f"{stem}/{name}") for name in _ARCHIVED_FILES if (cfg.root / name).is_file()]

    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for path, arc in entries:
            info = zipfile.ZipInfo(arc, date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = _FILE_MODE << 16
            zf.writestr(info, path.read_bytes())

    return target
