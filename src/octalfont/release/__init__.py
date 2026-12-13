"""Changeset-style versioning and release gates (``octalfont release ...``).

The same flow is used by this repository and by every font repository:

* a *changeset* is a small Markdown file in ``.changeset/`` that records one
  change and its bump level (``patch`` / ``minor`` / ``major``);
* ``release version`` consumes all pending changesets: it bumps the version
  file, prepends a section to ``CHANGELOG.md`` and deletes the changesets;
* ``release verify`` is the release gate: the version must have moved forward
  relative to the ``release`` branch and the changelog must describe it;
* ``release check`` tells a pull request that it needs a changeset.

Behaviour is configured by ``.changeset/config.json`` (see ``ReleaseConfig``).
"""

from ..errors import ReleaseError
from .changesets import Changeset, ChangesetStore
from .config import ReleaseConfig
from .service import ReleaseService
from .versions import FontScheme, SemverScheme, VersionScheme, scheme_for

__all__ = [
    "Changeset",
    "ChangesetStore",
    "FontScheme",
    "ReleaseConfig",
    "ReleaseError",
    "ReleaseService",
    "SemverScheme",
    "VersionScheme",
    "scheme_for",
]
