"""Turn built fonts into distributable artefacts."""

from .archive import make_archive
from .meta import add_meta

__all__ = ["add_meta", "make_archive"]
