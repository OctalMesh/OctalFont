"""Exceptions that the command line reports without a traceback."""


class OctalFontError(Exception):
    """Base class of every error caused by the project rather than by a bug."""


class ConfigError(OctalFontError, ValueError):
    """``font.yaml`` is missing, malformed or violates a Google Fonts rule."""


class ReleaseError(OctalFontError, RuntimeError):
    """A release rule was violated or a release file is malformed."""


class WebError(OctalFontError, RuntimeError):
    """The npm package cannot be built (no fonts, invalid name, ...)."""
