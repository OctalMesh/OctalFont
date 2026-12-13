"""README of the npm package."""

from __future__ import annotations

from ..config import FontConfig
from .faces import Face


def readme(cfg: FontConfig, name: str, version: str, faces: list[Face], subsets: list[str]) -> str:
    """Write the README of the package.

    Args:
        cfg: Family configuration.
        name: npm package name.
        version: npm package version.
        faces: Shipped faces.
        subsets: Shipped subsets.

    Returns:
        Markdown.
    """
    default = next((f for f in faces if f.variable and not f.italic), faces[0])
    weights = ", ".join(sorted({f.weight_css for f in faces}))
    variable = any(f.variable for f in faces)
    one = default.key if not default.variable else "variable"
    fallback = "monospace" if cfg.is_monospace else "sans-serif"

    return f"""# {cfg.family}

{cfg.description}

Self-hosted web font package of **{cfg.family}** (WOFF2, split by script). The files ship
inside your project, so no request goes to a third-party font server.

## Install

```sh
npm install {name}
```

## Use

Import the stylesheet once, anywhere your bundler accepts CSS (Vite, webpack, Next.js, Astro, ...):

```js
import "{name}";                 // default face, all subsets
```

```css
body {{
  font-family: '{cfg.family}', {fallback};
}}
```

Other entry points:

| Import | Contents |
|---|---|
| `{name}` | the default face ({one}), all subsets |
| `{name}/{one}.css` | {"the variable weight axis" if default.variable else "one weight"}, all subsets |
| `{name}/{subsets[0]}.css` | the default face, **{subsets[0]}** subset only |
| `{name}/files/*.woff2` | the raw font files, for your own `@font-face` |

Available weights: {weights}. Subsets: {", ".join(subsets)}. {"The font is variable: any weight in the range works with `font-weight`." if variable else ""}

No bundler? Link the stylesheet from `node_modules` or copy `files/` and the CSS next to your pages.

## Versioning

Package version `{version}` ships font version `{cfg.version}` (`MAJOR.MINOR` of the font
becomes `MAJOR.MINOR.0`: font `1.001` is package `1.1.0`).

## License

{cfg.copyright}

Licensed under the [SIL Open Font License 1.1](OFL.txt). The files in this package are
format conversions and script subsets of the fonts released at
[{cfg.repository}]({cfg.repository}).
"""
