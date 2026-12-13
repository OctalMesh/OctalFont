# OctalFont Documentation

Welcome to the **OctalFont** documentation.

OctalFont is the shared **build tool** and the home of the **Octal font families**.
The tool lives in this repository; every family is a separate repository,
mounted under `fonts/` as a Git submodule, as Google Fonts requires. Use the
sections below to navigate.

| Section                                                     | Description                                                      |
|-------------------------------------------------------------|------------------------------------------------------------------|
| [**Licensing**](licensing.md)                               | MIT (tool) and OFL (fonts) licensing explained                   |
| [**Releasing**](../RELEASING.md)                            | Changesets, release pull requests, tags and GitHub Releases      |
| [**Design / Overview**](design/README.md)                   | Design philosophy, geometric constraints, and visual goals       |
| [**Design / Sketches**](design/sketches/README.md)          | The sketchbook-to-font design workflow                           |
| [**Development Guide**](development.md)                     | Set up, run, build and try unreleased changes                    |
| [**Technical / Architecture**](technical/architecture.md)   | Layers of the tool's code and where new things go                |
| [**Technical / Metrics**](technical/metrics.md)             | UPM, vertical metrics, and the checks that guard them            |
| [**Technical / Axes**](technical/axes.md)                   | Weight axis definition and variable-font roadmap                 |
| [**Technical / Build**](technical/build.md)                 | How to install the tool and build a font                         |
| [**Technical / Configuration**](technical/configuration.md) | `font.yaml`, `composites.yaml` and `.changeset/config.json`      |

> [!TIP]
> GitHub automatically generates a navigable table of contents from the headings
> in each page. Click the **Outline** icon in the top-right of any file to jump
> between sections.

#

###### Table of Contents

- [Index](README.md)
- [Licensing](licensing.md)
- [Releasing](../RELEASING.md)

## Design

- [Overview](design/README.md)
- [Sketches](design/sketches/README.md)

## Development

- [Development Guide](development.md)

## Technical

- [Architecture](technical/architecture.md)
- [Metrics](technical/metrics.md)
- [Axes](technical/axes.md)
- [Building the Fonts](technical/build.md)
- [Configuration](technical/configuration.md)
