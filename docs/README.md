# OctalFont Documentation

Welcome to the **OctalFont** documentation.

OctalFont is the shared **build tool** and the home of the **Octal font families**.
The tool lives in this repository; every family is a separate repository, mounted
under `fonts/` as a Git submodule, as Google Fonts requires.

> [!NOTE]
> These pages are also published in the [Wiki](https://github.com/octalmesh/octalfont/wiki)
> with a sidebar. The Wiki is generated from this folder on every release: edit the
> files here, never in the Wiki.

## Start Here

| I want to...                      | Read                                                         |
|-----------------------------------|--------------------------------------------------------------|
| Build a font for the first time   | [Development Guide](development.md), then [Build](technical/build.md) |
| Understand how a release happens  | [Releasing](RELEASING.md)                                    |
| Know what I may do with the fonts | [Licensing](licensing.md)                                    |
| Contribute                        | [Contributing](CONTRIBUTING.md)                              |

## All Pages

| Section                                                     | Description                                                      |
|-------------------------------------------------------------|------------------------------------------------------------------|
| [**Licensing**](licensing.md)                               | MIT (tool) and OFL (fonts) licensing explained                   |
| [**Releasing**](RELEASING.md)                               | Changesets, release pull requests, tags and GitHub Releases      |
| [**Development Guide**](development.md)                     | Set up, run, build and try unreleased changes                    |
| [**Design / Overview**](design/README.md)                   | Design philosophy, geometric constraints, and visual goals       |
| [**Design / Sketches**](design/sketches/README.md)          | The sketchbook-to-font design workflow                           |
| [**Technical / Architecture**](technical/architecture.md)   | Layers of the tool's code and where new things go                |
| [**Technical / Metrics**](technical/metrics.md)             | UPM, vertical metrics, and the checks that guard them            |
| [**Technical / Axes**](technical/axes.md)                   | Weight axis definition and variable-font roadmap                 |
| [**Technical / Build**](technical/build.md)                 | How to install the tool and build a font                         |
| [**Technical / Configuration**](technical/configuration.md) | `font.yaml`, `composites.yaml` and `.changeset/config.json`      |

## Community

| Page                                         | Description                                          |
|----------------------------------------------|------------------------------------------------------|
| [Code of Conduct](CODE_OF_CONDUCT.md)        | How we treat each other                              |
| [Contributing](CONTRIBUTING.md)              | Branches, pull requests, changesets                  |
| [Security](SECURITY.md)                      | How to report a vulnerability                        |
| [Support](SUPPORT.md)                        | Where to ask and what to expect                      |
| [Accessibility](ACCESSIBILITY.md)            | What the tool supports and where it falls short      |

Ukrainian versions of the community files are in [`uk/`](uk/).

## What Lives Where

| Topic                                   | Here (OctalFont) | In each font repository |
|-----------------------------------------|:----------------:|:-----------------------:|
| Build tool, CI and release workflows    | yes              | no                      |
| Contribution, conduct, security rules   | yes              | linked                  |
| Design philosophy of the whole family   | yes              | no                      |
| Usage, glyph table, font accessibility  | no               | yes (`docs/`)           |
| `font.yaml`, sources, `OFL.txt`         | no               | yes                     |

> [!TIP]
> GitHub generates a table of contents from the headings of each page. Click the
> **Outline** icon in the top-right corner of any file to jump between sections.
