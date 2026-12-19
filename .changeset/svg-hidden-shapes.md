---
"octalfont": patch
---

The SVG reader skips shapes hidden with `fill="none"`, `display="none"` or
`visibility="hidden"` and honours a `viewBox` that does not start at 0 0.
