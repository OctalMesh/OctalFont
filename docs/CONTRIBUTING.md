<!--suppress HtmlDeprecatedAttribute -->
<h1 align="center">Contributing</h1>

<div align="center">
  <h6>
    <a rel="noopener noreferrer" href="../README.md">Readme</a>
    ·
    <a rel="noopener noreferrer" href="CODE_OF_CONDUCT.md">Code of Conduct</a>
    ·
    <a rel="noopener noreferrer" href="SECURITY.md">Security Policy</a>
    ·
    <a rel="noopener noreferrer" href="SUPPORT.md">Support</a>
    ·
    <a rel="noopener noreferrer" href="ACCESSIBILITY.md">Accessibility</a>
    ·
    <a rel="noopener noreferrer" href="RELEASING.md">Releasing</a>
    ·
    <a rel="noopener noreferrer" href="../LICENSE.md">License</a>
  </h6>
</div>

Thank you for your interest in **OctalFont**.

This repository is maintained and developed by the OctalMesh design team.
OctalFont is a curated typeface project. Core design decisions, including glyph
shapes, metrics, proportions, and stylistic direction are managed internally
to preserve consistency and long-term vision.

## Code of Conduct

All contributors are expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).<br />
Please be respectful, constructive, and professional in all interactions.

## Getting Started

With [Git](https://git-scm.com) and [uv](https://docs.astral.sh/uv/getting-started/installation/) installed:

```sh
git clone https://github.com/octalmesh/octalfont
cd octalfont
uv run poe setup      # download the font repositories
uv run poe check      # lint, format, types, tests
```

The [Development Guide](development.md) covers building fonts, testing an
unreleased CLI and working with the font submodules.

## How to Contribute

You can contribute in the following ways:

### 🐞 Reporting Bugs

Bug reports help improve quality and reliability of the font.

When opening an issue, please include:

- A clear and descriptive title
- Steps to reproduce the issue (if applicable)
- Expected and actual behavior
- Environment details (OS, application, browser, font version)
- Screenshots, font samples, or specimen images when relevant

Please search existing issues before opening a new one.<br />
Well-documented reports help us act faster and more accurately.

### 💡 Suggesting Improvements

Suggestions are welcome, especially when they improve quality or usability.

Please provide:

- A clear description of the problem or limitation
- Why the change would be beneficial
- Context or examples where the issue appears

Note that suggestions related to design direction may be discussed but are
not guaranteed to be accepted.

### 🔧 Submitting Pull Requests

1. Fork the repository
2. Create a new branch from the default branch
3. Make your changes, following existing style and conventions
4. Commit with clear, meaningful messages
5. Push your branch and open a pull request

Pull requests related to the font design itself may be closed without review
unless explicitly requested by the OctalMesh team.

Pull requests related to code (build scripts, tooling, tests, CI, or
infrastructure) may be considered if they:

- Are clearly scoped
- Follow existing project structure and conventions
- Do not alter the visual or stylistic output of the font

Please ensure that:

- The project builds successfully
- `uv run poe check` passes (lint, format, types, tests); `uv run poe fix`
  autofixes style
- A **changeset** is included: run `uv run octalfont release add` (or
  `uv run octalfont release add --empty` for docs, CI and test-only changes).
  Do not edit versions or `../CHANGELOG.md` by hand, see
  [RELEASING.md](RELEASING.md)
- The pull request title follows `type(scope): summary`, for example
  `fix(build): keep the glyph order stable` (types: `feat`, `fix`, `docs`,
  `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`)
- Changes are focused and not overly broad
- Related issues are referenced where relevant (`Closes #123`)

## What we *do not* accept

At this time, we do not accept:

- Pull requests introducing new glyphs, font styles, or design changes
- Stylistic redesigns or alternative interpretations of the typeface
- Automated, bulk-generated, or speculative modifications

This policy helps keep the font cohesive, intentional, and maintainable over
time.

## Review Process

- Maintainers may request changes or clarification
- Reviews focus on correctness, clarity, and maintainability
- Approval does not guarantee immediate merge

All decisions are made in the interest of long-term project quality and design
consistency.

## Licensing

- Font files are licensed under the SIL Open Font License (OFL), in each font
  repository
- Source code, scripts, and tooling in this repository are licensed under the
  [MIT License](../LICENSE.md)

By contributing, you agree that your contribution will be licensed under the
same license applicable to the part of the project you are contributing to.

#

<h6 align="center">
  Thank you for helping improve OctalFont ❤️<br />
  Even the strictest typography benefits from precise feedback.
</h6>
