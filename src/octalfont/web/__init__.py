"""Build a self-hostable npm package from the built fonts (``octalfont npm``).

The package follows the layout web developers know from Fontsource, so it can
be used without any configuration, and it is a plain redistribution of the
OFL-licensed font::

    <out>/<slug>/
        package.json        name, SemVer, license OFL-1.1, exports map
        index.css           default @font-face rules (all subsets, unicode-range)
        400.css, 700.css    one weight, all subsets          (static fonts)
        variable.css        the weight axis                  (variable fonts)
        latin-400.css ...   one subset of one weight
        files/*.woff2       the font files, one per subset, weight and style
        metadata.json       machine-readable summary
        OFL.txt, AUTHORS.txt, CONTRIBUTORS.txt (if any), README.md

Subsets come from the Google Fonts glyph sets the family targets (latin,
cyrillic, vietnamese), so browsers download only the scripts a page uses.
"""

from .naming import npm_version, package_name, slug
from .package import PackageBuilder, build_package
from .subsets import subset_codepoints, unicode_range

__all__ = [
    "PackageBuilder",
    "build_package",
    "npm_version",
    "package_name",
    "slug",
    "subset_codepoints",
    "unicode_range",
]
