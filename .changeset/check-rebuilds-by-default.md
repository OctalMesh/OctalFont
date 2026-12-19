---
"octalfont": minor
---

`octalfont check` now rebuilds the masters from the SVGs in memory instead of
trusting a possibly stale UFO on disk. `--cached` restores the old behaviour;
`--rebuild` is accepted and ignored.
