"""Glyph-set definitions (``GF_Latin_Core`` and friends).

The sets are FROZEN copies shipped in ``octalfont/data/glyphsets``: the upstream
``glyphsets`` package changed what ``GF_Cyrillic_Plus`` means between releases
(284 -> 93 glyphs), and a font under development must not shift targets silently.
A project may add or override sets in ``sources/glyphsets/<Name>.nam`` and
``<Name>.names.txt``.
"""

from __future__ import annotations

from importlib import resources
from pathlib import Path

from .info import glyph_info

BUNDLED = resources.files("octalfont") / "data" / "glyphsets"


class GlyphSets:
    """Glyph sets visible to one font project.

    Each instance has its own cache, so overrides of one family never leak into
    another one processed by the same interpreter.
    """

    def __init__(self, project_dir: Path | None = None) -> None:
        """Create a repository.

        Args:
            project_dir: Directory with the project's own sets, if any.
        """
        self.project_dir = project_dir
        self._unicodes: dict[str, list[int]] = {}
        self._names: dict[tuple[str, ...], dict[int, str]] = {}

    def _read(self, name: str, suffix: str) -> str:
        if self.project_dir is not None:
            local = self.project_dir / f"{name}{suffix}"

            if local.is_file():
                return local.read_text(encoding="utf-8")

        bundled = BUNDLED / f"{name}{suffix}"

        if not bundled.is_file():
            raise KeyError(f"unknown glyph set '{name}' (no {name}{suffix})")

        return bundled.read_text(encoding="utf-8")

    def unicodes(self, glyphset: str) -> list[int]:
        """List the code points of a glyph set.

        Args:
            glyphset: Set name, e.g. ``GF_Latin_Core``.

        Returns:
            The sorted code points.

        Raises:
            KeyError: If the set does not exist.
        """
        if glyphset not in self._unicodes:
            lines = (line.split("#", 1)[0].strip() for line in self._read(glyphset, ".nam").splitlines())
            self._unicodes[glyphset] = sorted(int(line, 16) for line in lines if line.startswith("0x"))

        return self._unicodes[glyphset]

    def _name_map(self, glyphsets: tuple[str, ...]) -> dict[int, str]:
        if glyphsets not in self._names:
            out: dict[int, str] = {}

            for glyphset in glyphsets:
                for line in self._read(glyphset, ".names.txt").splitlines():
                    name = line.strip()

                    if not name or name.startswith("#"):
                        continue

                    codepoint = glyph_info(name).unicode

                    if codepoint is not None:
                        out.setdefault(codepoint, name)

            self._names[glyphsets] = out

        return self._names[glyphsets]

    def name_for(self, codepoint: int, *glyphsets: str) -> str:
        """Find the nice name of a code point.

        Args:
            codepoint: The character to name.
            *glyphsets: Sets to search, in order of priority.

        Returns:
            The nice name, or ``uniXXXX`` when no set lists the character.
        """
        return self._name_map(glyphsets).get(codepoint) or f"uni{codepoint:04X}"

    def unencoded(self, glyphset: str) -> list[str]:
        """List the glyphs of a set that have no code point.

        These are alternates and special glyphs such as ``.notdef`` or
        ``periodcentered.loclCAT``; ``.nam`` files cannot express them.

        Args:
            glyphset: Set name, e.g. ``GF_Latin_Core``.

        Returns:
            Glyph names in file order.
        """
        names = (line.strip() for line in self._read(glyphset, ".names.txt").splitlines())

        return [n for n in names if n and not n.startswith("#") and glyph_info(n).unicode is None]
