# octalfont

## 0.2.0

### Minor Changes

- ad2f90b: Add `codepoints:` in `font.yaml` to give custom glyphs, such as logos, their own code points. They are also shipped
  in the npm package.

- 248ada6: Add `octalfont assets` (configurable SVG and PNG sets from `font.yaml`) and `svg.overflow`, which fixes capitals
  with accents on tall artboards sinking below the baseline.

## 0.1.0

### Minor Changes

- 8b4c48d: The `octalfont` command-line tool builds fonts from SVG sources (`sources`,
  `check`, `build`, `package`), builds self-hostable npm packages of the fonts
  (`npm`) and ships the changeset-based release flow (`release`) used by this
  repository and by every font repository.
