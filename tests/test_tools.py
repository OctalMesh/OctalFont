from __future__ import annotations

import os
import sys
from pathlib import Path

from octalfont.cli import main
from octalfont.tools import find_tool, tool_environment


def test_interpreter_tools_are_found_without_path(monkeypatch):
    monkeypatch.setenv("PATH", "")

    assert find_tool(Path(sys.executable).stem) is not None
    assert tool_environment()["PATH"].split(os.pathsep)[0] == str(Path(sys.executable).parent)


def test_doctor_reports_missing_submodules(tmp_path: Path, capsys):
    (tmp_path / ".gitmodules").write_text("", encoding="utf-8")
    (tmp_path / "fonts" / "titan").mkdir(parents=True)

    main(["--plain", "-C", str(tmp_path), "doctor"])

    assert "fonts/titan: missing" in capsys.readouterr().out
