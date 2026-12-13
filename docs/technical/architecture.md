# Architecture

Dependencies point downwards only: a layer never imports the ones above it.

```text
cli/  ui/                                  commands and console output
check/  assets/  publish/  web/  release/  one package per feature
sources/  composites/                      font construction
config/  glyphs/  gf.py  errors.py         the shared domain
```

| To add                | Do this                                                              |
|-----------------------|----------------------------------------------------------------------|
| a command             | subclass `Command` or `ProjectCommand`, add it to `COMMANDS`         |
| a check               | subclass `Check`, add it to `run_checks`                             |
| an asset format       | subclass `Renderer`, add it to `RENDERERS` and `FORMATS`             |
| a version scheme      | subclass `VersionScheme`, add it to `SCHEMES`                        |
| an output style       | subclass `Reporter`, choose it in `create_reporter`                  |

## Where a number belongs

- A choice of the designer goes into `font.yaml` or `composites.yaml`.
- A requirement of Google Fonts or OpenType goes into `gf.py`.
- A detail of an algorithm is a named constant next to the code using it.

Ruff enforces Google-style docstrings (`D`) and rejects unnamed values in
comparisons (`PLR2004`).
