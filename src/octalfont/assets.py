"""Generate a family's ``assets/`` from the same glyphs the font is built from.

Every output set ("target") is described in ``font.yaml``; nothing here is
specific to a family or to a consumer such as a README or Telegram::

    assets:
      readme:   {format: svg, out: assets/svg, frame: artboard}
      telegram: {format: png, out: assets/telegram-emoji, size: 100, padding: 0.2}

Glyphs are read from the freshly built UFO, so composites are included and the
vertical position is exactly the one the font uses.
"""

from __future__ import annotations

import json
import math
import re
import unicodedata
from dataclasses import dataclass, field, fields
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

from .composites import CompositeConfig
from .config import ConfigError, FontConfig
from .glyphnames import glyph_info
from .select import matches
from .ufobuild import build_master

MANIFEST = ".assets-manifest.json"
SUPERSAMPLE = 8
_HEX = re.compile(r"#(?:[0-9a-fA-F]{3}){1,2}")


@dataclass
class Target:
    name: str
    format: str                                                # "svg" | "png"
    out: str                                                   # output directory, relative to the font repository
    frame: str = "fixed"                                       # "fixed": same canvas for every glyph; "artboard": grows to fit the ink
    padding: float = 0.0                                       # air on each side, as a fraction of the artboard
    size: int = 100                                            # png: canvas side in pixels
    color: str = "#000000"                                     # png: ink colour
    antialias: bool = False                                    # png: smooth edges
    theme: dict = field(default_factory=dict)                  # svg: {light: "#000", dark: "#fff"}
    style: str = ""                                            # svg: raw CSS, replaces the CSS generated from `theme`
    keep_empty: bool = False                                   # also write glyphs without outlines (spaces are always written)
    include: list = field(default_factory=lambda: ["*"])
    exclude: list = field(default_factory=lambda: [".notdef"])


def load_targets(cfg: FontConfig) -> dict[str, Target]:
    known = {f.name for f in fields(Target)} - {"name"}
    out: dict[str, Target] = {}

    for name, raw in cfg.assets.items():
        unknown = set(raw or {}) - known

        if unknown:
            raise ConfigError(f"font.yaml: assets.{name}: unknown key(s) {', '.join(sorted(unknown))}")

        if not raw or "format" not in raw or "out" not in raw:
            raise ConfigError(f"font.yaml: assets.{name}: 'format' and 'out' are required")

        t = Target(name=name, **raw)

        if t.format not in ("svg", "png"):
            raise ConfigError(f"font.yaml: assets.{name}.format must be svg or png")

        if t.frame not in ("fixed", "artboard"):
            raise ConfigError(f"font.yaml: assets.{name}.frame must be fixed or artboard")

        if not (cfg.root / t.out).resolve().is_relative_to(cfg.root):
            raise ConfigError(f"font.yaml: assets.{name}.out must stay inside the repository")

        if not _HEX.fullmatch(t.color):
            raise ConfigError(f"font.yaml: assets.{name}.color must be a hex colour")

        out[name] = t

    return out


def _css(t: Target) -> str:
    if t.style:
        return t.style.strip()

    if not t.theme:
        return ""

    light = t.theme.get("light", "#000")
    css = [":root { color-scheme: light dark; }", f"svg * {{ fill: {light}; }}"]

    if "dark" in t.theme:
        css.append(f"@media (prefers-color-scheme: dark) {{ svg * {{ fill: {t.theme['dark']}; }} }}")

    return "\n".join(css)


def outline(ufo, name: str):
    """Decomposed outline of ``name`` with overlapping shapes merged, or None if empty."""
    import pathops

    rec = DecomposingRecordingPen(ufo)
    ufo[name].draw(rec)

    if not rec.value:
        return None

    path = pathops.Path()
    rec.replay(path.getPen())
    path.simplify()

    return path


def frame_for(cfg: FontConfig, t: Target, advance: float, ink) -> tuple[float, float, float, float, str]:
    """``(x0, y0, width, height, adjusted)`` of the visible area, in font units.

    ``adjusted`` is "", "shifted" or "scaled" (only ever set for the fixed frame).
    """
    side = cfg.metrics.cap_height  # the artboard in font units
    pad = t.padding * side
    size = side + 2 * pad
    x0, y0 = advance / 2 - size / 2, -pad

    if t.format == "png":
        art = round(t.size / (1 + 2 * t.padding))
        lead = (t.size - art + 1) // 2
        unit = side / art
        size = t.size * unit
        x0, y0 = advance / 2 - side / 2 - lead * unit, side + lead * unit - size

    if ink is None:
        return x0, y0, size, size, ""

    xmin, ymin, xmax, ymax = ink
    eps = size / t.size if t.format == "png" else 0.5  # ignore overflow below one pixel

    if t.frame == "artboard":
        left, bottom = min(x0, xmin), min(y0, ymin)
        return left, bottom, max(x0 + size, xmax) - left, max(y0 + size, ymax) - bottom, ""

    if xmin >= x0 - eps and ymin >= y0 - eps and xmax <= x0 + size + eps and ymax <= y0 + size + eps:
        return x0, y0, size, size, ""

    # Does not fit: first borrow the padding, then zoom out if still too big
    new = max(size, xmax - xmin, ymax - ymin)
    x0, y0 = x0 - (new - size) / 2, y0 - (new - size) / 2
    x0 = min(max(x0, xmax - new), xmin)
    y0 = min(max(y0, ymax - new), ymin)

    return x0, y0, new, new, "scaled" if new > size + eps else "shifted"


def _num(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")

    return "0" if s == "-0" else s


def render_svg(path, frame, unit: float, t: Target) -> str:
    """``unit`` converts font units back to artboard units, so viewBoxes match the sources."""
    x0, y0, w, h, _ = frame
    css = _css(t)
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_num(w / unit)} {_num(h / unit)}">']

    if css:
        lines.append("  <style>\n" + "\n".join(f"    {c.strip()}" for c in css.splitlines()) + "\n  </style>")

    if path is not None:
        pen = SVGPathPen(None, ntos=_num)
        k = 1 / unit
        path.draw(TransformPen(pen, (k, 0, 0, -k, -x0 * k, (y0 + h) * k)))
        lines.append(f'  <path d="{pen.getCommands()}"/>')

    return "\n".join(lines + ["</svg>"]) + "\n"


class _FlattenPen(BasePen):
    def __init__(self, steps: int = 16):
        super().__init__()
        self.contours: list[list[tuple[float, float]]] = []
        self.steps = steps

    def _moveTo(self, p):
        self.contours.append([p])

    def _lineTo(self, p):
        self.contours[-1].append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.contours[-1][-1]

        for i in range(1, self.steps + 1):
            u = i / self.steps
            v = 1 - u
            self.contours[-1].append(tuple(
                v**3 * p0[k] + 3 * v * v * u * p1[k] + 3 * v * u * u * p2[k] + u**3 * p3[k] for k in (0, 1)
            ))


def _rasterize(contours, side: int) -> bytearray:
    """Even-odd scanline fill, sampling pixel centres (input contours must not overlap)."""
    buf = bytearray(side * side)
    edges = [(a, b) for c in contours for a, b in zip(c, c[1:] + c[:1], strict=True) if a[1] != b[1]]

    for row in range(side):
        y = row + 0.5
        xs = sorted(
            a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            for a, b in edges
            if min(a[1], b[1]) <= y < max(a[1], b[1])
        )

        for left, right in zip(xs[0::2], xs[1::2], strict=False):
            i, j = max(0, math.ceil(left - 0.5)), min(side, math.ceil(right - 0.5))

            if j > i:
                buf[row * side + i:row * side + j] = b"\xff" * (j - i)

    return buf


def render_png(path, frame, t: Target):
    """Indexed-colour PNG: one ink colour on a transparent background."""
    from PIL import Image

    x0, y0, w, h, _ = frame
    big = t.size * SUPERSAMPLE
    k = big / max(w, h)
    pen = _FlattenPen()

    if path is not None:
        dx, dy = (big - w * k) / 2, (big - h * k) / 2
        path.draw(TransformPen(pen, (k, 0, 0, -k, dx - x0 * k, dy + (y0 + h) * k)))

    mask = Image.frombytes("L", (big, big), bytes(_rasterize(pen.contours, big))).reduce(SUPERSAMPLE)

    if not t.antialias:
        mask = mask.point(lambda v: 255 if v >= 128 else 0)

    hexa = t.color.lstrip("#")
    hexa = "".join(c * 2 for c in hexa) if len(hexa) == 3 else hexa
    rgb = [int(hexa[i:i + 2], 16) for i in (0, 2, 4)]
    img = Image.new("P", (t.size, t.size))

    if t.antialias:  # palette index == opacity
        img.putdata(mask.tobytes())
        img.putpalette(rgb * 256)
        img.info["transparency"] = bytes(range(256))
    else:  # index 0 transparent, 1 ink
        img.putdata(mask.point(lambda v: 1 if v else 0).tobytes())
        img.putpalette(rgb * 2)
        img.info["transparency"] = 0

    return img


_GROUPS = {"Lu": "uppercase", "Ll": "lowercase", "Nd": "digits", "Mn": "marks", "Sk": "marks", "Lm": "marks",
           "Zs": "punctuation"}


def _group(name: str, sources: dict[str, str]) -> str:
    """Folder of the source SVG; composites are sorted by Unicode category.

    Folders also keep ``A.png`` and ``a.png`` apart on case-insensitive disks.
    """
    if name in sources:
        return sources[name]

    uni = glyph_info(name).unicode

    if uni is None:
        return "other"

    cat = unicodedata.category(chr(uni))

    return _GROUPS.get(cat) or ("punctuation" if cat.startswith("P") else "symbols")


def _clean_stale(directory: Path, written: list[str]) -> None:
    """Delete files a previous run generated and this one did not; hand-made files are never touched."""
    manifest = directory / MANIFEST
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else []

    for rel in set(old) - set(written):
        stale = (directory / rel).resolve()

        if stale.is_relative_to(directory.resolve()):
            stale.unlink(missing_ok=True)

    manifest.write_text(json.dumps(sorted(written), indent=2) + "\n", encoding="utf-8")


def build_assets(cfg: FontConfig, only: list[str] | None = None) -> dict[str, dict]:
    targets = load_targets(cfg)

    if not targets:
        raise ConfigError("font.yaml: no 'assets' targets configured")

    missing = [n for n in only or [] if n not in targets]

    if missing:
        raise ConfigError(f"unknown asset target(s): {', '.join(missing)} (have: {', '.join(targets)})")

    targets = {n: t for n, t in targets.items() if not only or n in only}
    comp = CompositeConfig.load(cfg.sources / cfg.composites_file)
    written: dict[str, list[str]] = {n: [] for n in targets}
    report = {n: {"files": 0, "shifted": [], "scaled": [], "empty": []} for n in targets}
    unit = cfg.metrics.cap_height / cfg.svg.artboard

    for master in cfg.masters:
        ufo, _, _ = build_master(cfg, master, comp)
        sources = {p.stem: p.parent.name for p in (cfg.sources / master.svg).rglob("*.svg")
                   if p.parent != cfg.sources / master.svg}
        style = master.style.replace(" ", "") if len(cfg.masters) > 1 else ""
        paths = {name: outline(ufo, name) for name in ufo.keys()}

        for tname, t in targets.items():
            for name in ufo.lib["public.glyphOrder"]:
                if not matches(name, t.include) or matches(name, t.exclude):
                    continue

                path, uni = paths[name], glyph_info(name).unicode

                if path is None and not t.keep_empty and not (uni is not None and unicodedata.category(chr(uni)) == "Zs"):
                    report[tname]["empty"].append(name)
                    continue

                frame = frame_for(cfg, t, ufo[name].width, path.bounds if path is not None else None)

                if frame[4]:
                    report[tname][frame[4]].append(name)

                rel = Path(style) / _group(name, sources) / f"{name}.{t.format}"
                dest = cfg.root / t.out / rel
                dest.parent.mkdir(parents=True, exist_ok=True)

                if t.format == "svg":
                    dest.write_text(render_svg(path, frame, unit, t), encoding="utf-8", newline="\n")
                else:
                    render_png(path, frame, t).save(dest, optimize=True)

                written[tname].append(rel.as_posix())

    for tname, t in targets.items():
        (cfg.root / t.out).mkdir(parents=True, exist_ok=True)
        _clean_stale(cfg.root / t.out, written[tname])
        report[tname]["files"] = len(written[tname])

    return report
