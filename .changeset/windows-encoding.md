---
"octalfont": patch
---

Stop crashing when redirected output cannot encode a character (Windows code
pages), and read git output as UTF-8. Generated `config.yaml` and asset
manifests now use LF line endings on Windows too.
