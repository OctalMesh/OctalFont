<!--suppress HtmlDeprecatedAttribute -->
<h1 align="center">Accessibility</h1>

<div align="center">
  <h6>
    <a rel="noopener noreferrer" href="../README.md">Readme</a>
    ·
    <a rel="noopener noreferrer" href="CODE_OF_CONDUCT.md">Code of Conduct</a>
    ·
    <a rel="noopener noreferrer" href="CONTRIBUTING.md">Contributing</a>
    ·
    <a rel="noopener noreferrer" href="SECURITY.md">Security Policy</a>
    ·
    <a rel="noopener noreferrer" href="SUPPORT.md">Support</a>
    ·
    <a rel="noopener noreferrer" href="RELEASING.md">Releasing</a>
    ·
    <a rel="noopener noreferrer" href="../LICENSE.md">License</a>
  </h6>
</div>

OctalFont aims to make building and using the Octal typefaces possible with
different input methods, assistive technologies and display preferences.

This page covers the **tool and its documentation**. How a particular typeface
reads (look-alike characters, weights, sizes) is a property of the font, so it
is described in the font's own repository, for example
[Octal Titan](https://github.com/octalmesh/octalfont-titan/blob/release/docs/ACCESSIBILITY.md).

## What Is Supported

| Area                     | Details                                                                                                                                              |
|--------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Plain-text interface** | The CLI is text only; with `--plain`, in a pipe, or when `CI`, `GITHUB_ACTIONS` or `OCTALFONT_PLAIN` is set, it prints no colors, tables or spinners |
| **Keyboard only**        | Every task is a command; nothing needs a mouse. `octalfont release add` asks questions only in a terminal; `--bump` and `--message` replace them     |
| **Screen readers**       | Documentation is Markdown with a heading hierarchy, descriptive link text and tables with header rows                                                |
| **Light and dark**       | Logos and badges in the READMEs switch with `prefers-color-scheme`, and every image has alternative text                                             |
| **Languages**            | The community files (Code of Conduct, Contributing, Security, Support) are available in English and Ukrainian                                        |
| **Open fonts**           | The OFL allows readers, schools and tools to substitute or modify the fonts                                                                          |

## Known Limitations

- **Diagrams.** Mermaid diagrams are drawn as images and are not read as a graph
  by screen readers. Every diagram is followed or preceded by a text description
  of the same flow.
- **Colored output.** The CLI does not read the `NO_COLOR` variable; use `--plain`
  or `OCTALFONT_PLAIN=1` instead.
- **Translations.** Only the community files have a Ukrainian version; technical
  documentation is English only.
- **Formal audit.** No formal WCAG conformance audit has been completed yet.

## Reporting Accessibility Issues

If you meet a barrier in the tool, the documentation or the repository pages,
please let us know:

- [Open an issue](https://github.com/octalmesh/octalfont/issues) with the
  command or page, your OS, assistive technology (if applicable) and steps to
  reproduce
- Or email <contact@octalmesh.com>

#

<h6 align="center">
  Accessibility is a big priority for OctalFont.<br />
  If you have ideas or feedback, please reach out.
</h6>
