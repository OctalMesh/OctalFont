---
"octalfont": patch
---

`octalfont build` now adds the `meta` table to every built TTF, OTF and WOFF2
(it used to touch only TTF), reports the count per format and fails clearly when
gftools produced nothing. `postprocess` accepts OTF and WOFF2.
