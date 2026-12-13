"""External programs the tool runs."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def _scripts_dir() -> Path:
    """Directory of the console scripts that belong to the running interpreter."""
    return Path(sys.executable).parent


def find_tool(name: str) -> str | None:
    """Locate a program, preferring the environment octalfont is installed in.

    ``uv tool install`` and a non-activated venv expose only ``octalfont`` on
    ``PATH``, so its own directory has to be searched first.

    Args:
        name: Program name without extension.

    Returns:
        Its path, or ``None``.
    """
    return shutil.which(name, path=str(_scripts_dir())) or shutil.which(name)


def tool_environment() -> dict[str, str]:
    """Environment for child processes that call other tools by name.

    Returns:
        A copy of the environment with the interpreter's scripts first on ``PATH``.
    """
    path = os.pathsep.join([str(_scripts_dir()), os.environ.get("PATH", "")])

    return {**os.environ, "PATH": path}
