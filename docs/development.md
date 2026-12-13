# Development Guide

Everything needed to go from an empty computer to a built font.

## 1. Install two programs

| Program | Windows (PowerShell)                                  | macOS              | Linux                                             |
|---------|-------------------------------------------------------|--------------------|---------------------------------------------------|
| Git     | `winget install --id Git.Git -e`                      | `brew install git` | your package manager                              |
| uv      | `winget install --id=astral-sh.uv -e`                 | `brew install uv`  | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

Open a **new** terminal afterwards. You do not need to install Python: `uv`
downloads the version named in `.python-version`.

**macOS and Linux, only to build fonts:** the compiler needs the cairo library
(`brew install cairo pkg-config` or `sudo apt install libcairo2-dev pkg-config`).
Windows needs nothing extra.

## 2. Get the project

```sh
git clone https://github.com/OctalMesh/OctalFont
cd OctalFont
uv run poe setup      # downloads the font repositories into fonts/
uv run poe doctor     # tells you what is missing
uv run poe check      # lint, format, types, tests
```

## 3. How it works

```text
uv run poe check
│      │   └── a task from [tool.poe.tasks] in pyproject.toml
│      └────── poe, the task runner
└───────────── creates .venv, installs the project and its dev tools, then runs the rest
```

There is no separate "install" step: the first `uv run` does it. The project is
installed in **editable** mode, so a change in `src/` applies to the next command.

The repository holds the **tool** (`src/`). Each folder in `fonts/` is a separate
Git repository with one **font family**: its drawings and `font.yaml`.

## 4. Commands

Run `uv run poe` to list them.

| Command                           | What it does                                  |
|-----------------------------------|-----------------------------------------------|
| `uv run poe check`                | everything CI checks                          |
| `uv run poe fix`                  | autofix lint problems and format              |
| `uv run poe test`                 | tests only                                    |
| `uv run poe build titan`          | compile a family into `fonts/titan/fonts/`    |
| `uv run poe font titan check`     | glyph coverage and vertical metrics           |
| `uv run poe font titan sources`   | regenerate UFOs from the SVG drawings         |
| `uv run poe font titan assets`    | render the SVG / PNG sets                     |
| `uv run poe font titan package`   | release zip in `dist/`                        |
| `uv run poe font titan npm`       | npm package in `dist/npm/` (build first)      |
| `uv run octalfont --help`         | the CLI itself                                |

Replace `titan` with `cuprum` or `mercury`. `check` exits with an error while
required glyphs are missing; that is expected for unfinished families.

## 5. Try your changes without a release

**Inside this repository** nothing has to be done: `uv run octalfont ...` and
all `poe` tasks already run your working copy.

**As a normal command, from any folder** (like `npm link`):

```sh
uv run poe dev-install       # `octalfont` now runs your working copy
octalfont doctor             # shows which folder it runs from
uv run poe dev-uninstall
```

If `octalfont` is not found, run `uv tool update-shell` and open a new terminal.

**In a separately cloned font repository** that sits next to `OctalFont/`:

```sh
uv venv --python 3.12
uv pip install -e "../OctalFont[build,assets]"
uv run octalfont build
```

`uv pip install -r requirements.txt` switches back to the pinned release.

## 6. Change a font

A folder in `fonts/` has its own history, so it needs its own commit:

```sh
cd fonts/titan
git switch dev                  # submodules start on a detached commit
# edit sources/svg or sources/font.yaml
uv run octalfont sources        # regenerate UFOs; commit them too
uv run octalfont release add    # describe the change
git add -A
git commit -m "feat: draw dotless i"
git push
```

Then record the new commit in the main repository, if you want it to point there:

```sh
cd ../..
git add fonts/titan
git commit -m "chore: update titan"
```

## 7. Open a pull request

```sh
uv run poe check
uv run octalfont release add    # or `release add --empty` for docs and CI only
```

Pull requests target `dev`. See [CONTRIBUTING.md](../CONTRIBUTING.md) and
[RELEASING.md](../RELEASING.md).

## Troubleshooting

| Problem                                   | Fix                                                        |
|-------------------------------------------|------------------------------------------------------------|
| `uv` is not recognized                    | install it (step 1) and open a new terminal                |
| `font.yaml not found`                     | `uv run poe setup`                                         |
| `gftools not found`                       | use `uv run poe build <name>`                              |
| `pycairo` fails to build (macOS, Linux)   | install cairo (step 1)                                     |
| the environment seems broken              | delete the `.venv` folder and run the command again        |
| CI: "Generated sources are stale"         | `uv run poe font <name> sources`, then commit `sources/`   |
