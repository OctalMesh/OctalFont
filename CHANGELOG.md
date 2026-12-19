# octalfont

## 0.4.0

### Minor Changes

- 0e85497: `octalfont check` now rebuilds the masters from the SVGs in memory instead of
  trusting a possibly stale UFO on disk. `--cached` restores the old behaviour;
  `--rebuild` is accepted and ignored.

- d52f8a7: `composites.yaml` overrides accept `side: above|below` per glyph and mark. Titan
  uses it so the Latvian `gcommaaccent` no longer hangs its comma below the
  descender.

### Patch Changes

- b132cc8: `octalfont build` now adds the `meta` table to every built TTF, OTF and WOFF2
  (it used to touch only TTF), reports the count per format and fails clearly when
  gftools produced nothing. `postprocess` accepts OTF and WOFF2.

- bffd146: `octalfont check` warns about glyphs of a glyph set that have no code point
  (`.notdef`, `caroncomb.alt`, locl alternates) and are not drawn.

- d489ff6: Command errors no longer print tracebacks: a failing gftools run and a missing
  file are reported cleanly, and exit codes now tell causes apart (2 project or
  config, 3 missing tool, 4 failed build).

- b669440: Release tooling: changesets ignore blank front matter lines and keep the
  strongest bump of repeated lines, `release add` fails instead of overwriting
  after 50 name collisions, the `[project]` version regex no longer reads into
  other tables, and CRLF files keep their line endings.

- 419e631: The SVG reader skips shapes hidden with `fill="none"`, `display="none"` or
  `visibility="hidden"` and honours a `viewBox` that does not start at 0 0.

## 0.3.0

### Minor Changes

- 3b2bd32: Configure the fallback `.notdef` with `notdef:` in `font.yaml`. The npm README
  and keywords now follow the family instead of assuming a monospaced Octal font,
  and glyph-set overrides no longer leak between projects.

- 97aaeb3: Add `poe setup`, `doctor`, `build` and `dev-install` tasks, the
  `octalfont doctor` command and a pinned Python version for `uv`.

- 3b2bd32: Split the tool into feature packages with class-based commands, checks,
  renderers and version schemes. Python import paths changed; the command line
  did not.

- 3b2bd32: Show colours, tables and spinners in interactive terminals. CI and pipes keep
  plain text; `--plain` forces it.

### Patch Changes

- 3b2bd32: The Quality workflow now also checks formatting and types.

- 97aaeb3: Add a Development Guide and a quick start to the contributing files.

- 3b2bd32: Build `í`, `ĵ` and similar letters on the dotless base. When
  `idotless`/`jdotless` is not drawn they are now reported as missing instead of
  being built with the dot.

- 97aaeb3: Find `gftools` next to the interpreter, so `octalfont build` works from a global
  or non-activated install.

- 3b2bd32: Document the code with Google-style docstrings, enforced by Ruff together with a
  ban on magic numbers.

- 3b2bd32: Add cross-platform tasks: `uv run poe check`, `fix`, `test` and
  `font <name> <step>`.

- 3b2bd32: Lint with an extended Ruff rule set, format the code with `ruff format` and type
  check it with `ty`.

- 97aaeb3: Stop crashing when redirected output cannot encode a character (Windows code
  pages), and read git output as UTF-8. Generated `config.yaml` and asset
  manifests now use LF line endings on Windows too.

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
