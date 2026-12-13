"""Fixed requirements of Google Fonts and OpenType.

These are rules of the platform, not design decisions, so they are deliberately
not configurable per family. Anything a designer may choose belongs in
``font.yaml`` or ``composites.yaml``.

See https://googlefonts.github.io/gf-guide/requirements.html.
"""

OFL_URL = "https://openfontlicense.org"
OFL_LICENSE = (
    "This Font Software is licensed under the SIL Open Font License, "
    f"Version 1.1. This license is available with a FAQ at: {OFL_URL}"
)

# ascender + |descender|, as a fraction of the em
MIN_LINE_HEIGHT = 1.2
MAX_LINE_HEIGHT = 1.3

# Longest allowed "Family Style" name
MAX_FULL_NAME_LENGTH = 32

# U+1EAE (A + breve + acute) is the tallest glyph Vietnamese needs
VIETNAMESE_BASE = 0x0041
VIETNAMESE_MARKS = (0x0306, 0x0301)

# Weights that form a RIBBI family together with their italics
REGULAR_WEIGHT = 400
BOLD_WEIGHT = 700

VENDOR_ID_LENGTH = 4

# OS/2 fsSelection bit 7: USE_TYPO_METRICS
FS_SELECTION_USE_TYPO_METRICS = 7
# OS/2 PANOSE of a monospaced Latin text face (family kind 2, proportion 9)
PANOSE_MONOSPACED = (2, 0, 0, 9, 0, 0, 0, 0, 0, 0)
