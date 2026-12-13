from __future__ import annotations

from pathlib import Path

import pytest

from octalfont.assets import AssetExporter
from octalfont.config import SvgSettings, load_config
from octalfont.errors import ConfigError

YAML = """
family: Demo
version: "0.000"
copyright_year: 2025
repository: https://example.com/demo
vendor_id: DEMO
designer: Someone
svg: {artboard: 1000, overflow: {up: [Lu]}}
assets:
  web: {format: svg, out: assets/svg, frame: artboard, theme: {light: "#000", dark: "#fff"}}
  emoji: {format: png, out: assets/png, size: 100, padding: 0.2}
"""
SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}"><rect x="0" y="{y}" width="1000" height="{rh}"/></svg>'


@pytest.fixture
def project(tmp_path: Path) -> Path:
    for folder, name, h in (("uppercase", "A", 1000), ("lowercase", "a", 1000), ("uppercase", "B", 1200)):
        d = tmp_path / "sources" / "svg" / folder
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{name}.svg").write_text(SVG.format(h=h, y=0, rh=h), encoding="utf-8")

    (tmp_path / "sources" / "font.yaml").write_text(YAML, encoding="utf-8")

    return tmp_path


def test_baseline_direction():
    svg = SvgSettings(overflow={"up": ["Lu"], "center": ["dollar"]})

    assert svg.baseline("p", 1200) == 1000
    assert svg.baseline("A", 1200) == 1200
    assert svg.baseline("dollar", 1200) == 1100
    assert svg.baseline("A", 1000.021) == 1000


def test_frames_and_cleanup(project: Path):
    from PIL import Image

    keep = project / "assets" / "png" / "logo.png"
    keep.parent.mkdir(parents=True)
    keep.write_bytes(b"hand made")

    AssetExporter(load_config(project)).export()

    def alpha_box(rel):
        return Image.open(project / "assets" / "png" / rel).convert("RGBA").getchannel("A").getbbox()

    assert alpha_box("uppercase/A.png") == (15, 15, 86, 86)
    assert alpha_box("uppercase/B.png") == (15, 1, 86, 86)
    assert "prefers-color-scheme: dark" in (project / "assets/svg/uppercase/A.svg").read_text(encoding="utf-8")
    assert 'viewBox="0 0 1000 1200"' in (project / "assets/svg/uppercase/B.svg").read_text(encoding="utf-8")

    (project / "sources/svg/lowercase/a.svg").unlink()
    AssetExporter(load_config(project)).export()

    assert not (project / "assets/png/lowercase/a.png").exists()
    assert keep.exists()


def test_unknown_key_is_rejected(project: Path):
    path = project / "sources" / "font.yaml"
    path.write_text(YAML.replace("size: 100", "sise: 100"), encoding="utf-8")

    with pytest.raises(ConfigError, match="sise"):
        AssetExporter(load_config(project)).export()
