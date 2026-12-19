---
"octalfont": patch
---

Release tooling: changesets ignore blank front matter lines and keep the
strongest bump of repeated lines, `release add` fails instead of overwriting
after 50 name collisions, the `[project]` version regex no longer reads into
other tables, and CRLF files keep their line endings.
