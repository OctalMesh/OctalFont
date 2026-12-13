"""The configuration of one font family, read from ``sources/font.yaml``."""

from .loader import load_config
from .model import FontConfig, Master, Metrics, Notdef, Spacing, SvgSettings
from .naming import validate_family_name

__all__ = [
    "FontConfig",
    "Master",
    "Metrics",
    "Notdef",
    "Spacing",
    "SvgSettings",
    "load_config",
    "validate_family_name",
]
