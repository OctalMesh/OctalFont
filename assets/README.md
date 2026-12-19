<!--suppress HtmlDeprecatedAttribute, HtmlUnknownTarget -->
<h1 align="center">Assets</h1>

<div align="center">
  <h6>
    <a rel="noopener noreferrer" href="../README.md">Readme</a>
    ·
    <a rel="noopener noreferrer" href="../docs/README.md">Documentation</a>
    ·
    <a rel="noopener noreferrer" href="../LICENSE.md">License</a>
  </h6>
</div>

Branding of the OctalFont project: the logo in every variant the READMEs need.
Glyph previews and emoji packs belong to each font and live in the font's own
repository (see `assets/` of
[octalfont-titan](https://github.com/octalmesh/octalfont-titan/tree/release/assets)).

```text
assets/
├── README.md     this guide
└── logo/
    ├── ai/       Illustrator masters (source of truth)
    ├── svg/      vector exports, used by the READMEs
    └── png/      raster exports
```

> [!IMPORTANT]
> The font repositories load the logo straight from this folder, for example
> `https://raw.githubusercontent.com/octalmesh/octalfont/release/assets/logo/svg/octalfont.svg`.
> **Do not rename or move these files** without updating every font repository.

### Logo Variants

| Name                                   | Look                                                       |
|----------------------------------------|------------------------------------------------------------|
| `octalfont`                            | One line, `OCTALFONT`; the default for wide spaces         |
| `octal_font`                           | One line with a space, `OCTAL FONT`                        |
| `octal_font_left`, `_center`, `_right` | Two lines, `OCTAL` over `FONT`, aligned left, center or right |
| `octal_font_scaled`                    | Two lines scaled to the same width, for narrow spaces      |
| `font`, `f`                            | Short forms (`FONT`, `F`) for avatars and favicons         |

Each name exists as `.ai`, `.svg` and `.png`. A suffix `_white` (SVG and PNG only)
is the same logo in white, for **dark** backgrounds.

## Using an Asset

GitHub shows the page in a light or a dark theme, so pick an asset with
`<picture>`:

```html
<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/logo/svg/octalfont.svg">
  <img alt="OctalFont" src="assets/logo/svg/octalfont_white.svg">
</picture>
```

For narrow screens add `<source media="(max-width: 480px)">` with a compact
variant, as the [root README](../README.md) does. Always give the image an `alt`
text.

## Adding or Changing an Asset

1. Edit the `.ai` master, never the exported files.
2. Export the SVG and the PNG with the same name; export the `_white` pair too.
3. Open the result in light and dark GitHub themes before opening a pull request.

#

<h6 align="center">
  Perfectly aligned, pixel-perfect, and always in the right place.
</h6>
