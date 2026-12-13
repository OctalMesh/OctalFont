"""Console output: plain for pipes and CI, rich for people at a terminal."""

from __future__ import annotations

import os
import sys

from .base import Reporter, SourcesRow
from .plain import PlainReporter

__all__ = ["PlainReporter", "Reporter", "SourcesRow", "create_reporter"]

_PLAIN_VARIABLES = ("CI", "GITHUB_ACTIONS", "OCTALFONT_PLAIN")


def create_reporter(plain: bool = False) -> Reporter:
    """Choose the output style.

    Args:
        plain: Force plain text.

    Returns:
        A rich reporter only for an interactive terminal outside CI.
    """
    if plain or not sys.stdout.isatty() or any(os.environ.get(name) for name in _PLAIN_VARIABLES):
        return PlainReporter()

    from .rich import RichReporter

    return RichReporter()
