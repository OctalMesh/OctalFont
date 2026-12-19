---
"octalfont": patch
---

Command errors no longer print tracebacks: a failing gftools run and a missing
file are reported cleanly, and exit codes now tell causes apart (2 project or
config, 3 missing tool, 4 failed build).
