"""Mirror the ``docs/`` folder into the GitHub Wiki of the repository.

The wiki is a flat set of pages, so ``docs/technical/build.md`` becomes
``Technical-Build.md`` and ``docs/README.md`` becomes ``Home.md``. Relative
links are rewritten to wiki pages or to absolute GitHub URLs, a sidebar and a
footer are generated, and every page gets a note that it is generated.

Usage: ``python wiki_sync.py <repo-root> <wiki-dir> <owner/name> <branch>``
"""

from __future__ import annotations

import posixpath
import re
import sys
from pathlib import Path

DOCS = "docs"
HOME = "Home"
MARKDOWN_LINK = re.compile(r"(!?\[[^\]]*\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
HTML_ATTRIBUTE = re.compile(r"\b(href|src|srcset)=\"([^\"]+)\"")
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
FIRST_ORDER = ["Contributing", "Code-Of-Conduct", "Security", "Support", "Accessibility", "Releasing"]
GROUP_TITLES = {"uk": "Українська"}
EXTERNAL = ("http://", "https://", "mailto:", "#", "data:", "//")


def page_name(relative: Path) -> str:
    """Return the wiki page name for a file path relative to ``docs/``.

    Args:
        relative: Path of a Markdown file relative to ``docs/``.

    Returns:
        The page name without extension, for example ``Technical-Build``.
    """
    parts = list(relative.with_suffix("").parts)

    if parts[-1].lower() == "readme":
        parts = parts[:-1]

    if not parts:
        return HOME

    words = [word.capitalize() for part in parts for word in re.split(r"[_\-\s]+", part) if word]

    return "-".join(words)


def rewrite_target(target: str, source: Path, root: Path, repo: str, branch: str, pages: dict[Path, str]) -> str:
    """Turn a relative link target of a source page into a wiki-ready target.

    Args:
        target: The link target as written in the source file.
        source: Path of the source file relative to the repository root.
        root: Repository root.
        repo: ``owner/name`` of the repository.
        branch: Branch that absolute links should point to.
        pages: Map of repository-relative Markdown paths to wiki page names.

    Returns:
        The target to write into the wiki page.
    """
    if target.startswith(EXTERNAL):
        return target

    path, _, anchor = target.partition("#")
    resolved = Path(posixpath.normpath(posixpath.join(source.parent.as_posix(), path)))
    suffix = f"#{anchor}" if anchor else ""

    if resolved in pages:
        return pages[resolved] + suffix

    if resolved.suffix.lower() in IMAGE_SUFFIXES:
        return f"https://raw.githubusercontent.com/{repo}/{branch}/{resolved.as_posix()}"

    kind = "tree" if (root / resolved).is_dir() or not resolved.suffix else "blob"

    return f"https://github.com/{repo}/{kind}/{branch}/{resolved.as_posix()}{suffix}"


def convert(text: str, source: Path, root: Path, repo: str, branch: str, pages: dict[Path, str]) -> str:
    """Rewrite every relative link of a Markdown page.

    Args:
        text: Markdown of the source page.
        source: Path of the source file relative to the repository root.
        root: Repository root.
        repo: ``owner/name`` of the repository.
        branch: Branch that absolute links should point to.
        pages: Map of repository-relative Markdown paths to wiki page names.

    Returns:
        Markdown for the wiki page, ending with a note that it is generated.
    """

    def markdown(match: re.Match[str]) -> str:
        return match.group(1) + rewrite_target(match.group(2), source, root, repo, branch, pages) + match.group(3)

    def html(match: re.Match[str]) -> str:
        return f'{match.group(1)}="{rewrite_target(match.group(2), source, root, repo, branch, pages)}"'

    text = HTML_ATTRIBUTE.sub(html, MARKDOWN_LINK.sub(markdown, text))
    origin = f"https://github.com/{repo}/blob/{branch}/{source.as_posix()}"
    note = (
        f"_Generated from [`{source.as_posix()}`]({origin}). Edit that file; changes made in the wiki are overwritten._"
    )

    return f"{text.rstrip()}\n\n---\n\n{note}\n"


def sidebar(pages: dict[Path, str]) -> str:
    """Build ``_Sidebar.md`` from the page names.

    Args:
        pages: Map of repository-relative Markdown paths to wiki page names.

    Returns:
        Markdown of the sidebar.
    """
    docs = Path(DOCS)
    top = {name: path for path, name in pages.items() if path.parent == docs}
    top.pop(HOME, None)
    ordered = [name for name in FIRST_ORDER if name in top]
    ordered += sorted(name for name in top if name not in ordered)
    lines = [f"**[Home]({HOME})**", ""]
    lines += [f"- [{name.replace('-', ' ')}]({name})" for name in ordered]

    groups: dict[str, list[str]] = {}

    for path, name in sorted(pages.items()):
        if path.parent != docs:
            groups.setdefault(path.relative_to(docs).parts[0], []).append(name)

    for group, names in sorted(groups.items()):
        title = GROUP_TITLES.get(group, group.capitalize())
        lines += ["", f"**{title}**", ""]
        prefix = group.capitalize() + "-"
        lines += [f"- [{name.removeprefix(prefix).replace('-', ' ')}]({name})" for name in names]

    return "\n".join(lines) + "\n"


def footer(repo: str, branch: str) -> str:
    """Build ``_Footer.md``.

    Args:
        repo: ``owner/name`` of the repository.
        branch: Branch the pages are generated from.

    Returns:
        Markdown of the footer.
    """
    folder = f"https://github.com/{repo}/tree/{branch}/{DOCS}"

    return f"This wiki is generated from [`{DOCS}/`]({folder}) on every release. Edit the files there.\n"


def sync(root: Path, wiki: Path, repo: str, branch: str) -> list[str]:
    """Replace the content of the wiki checkout with the converted docs.

    Args:
        root: Repository root.
        wiki: Directory with a clone of the wiki repository.
        repo: ``owner/name`` of the repository.
        branch: Branch that absolute links should point to.

    Returns:
        Names of the written pages.
    """
    sources = sorted((root / DOCS).rglob("*.md"))
    pages = {path.relative_to(root): page_name(path.relative_to(root / DOCS)) for path in sources}

    for old in wiki.glob("*.md"):
        old.unlink()

    for path in sources:
        relative = path.relative_to(root)
        text = path.read_text(encoding="utf-8")
        (wiki / f"{pages[relative]}.md").write_text(
            convert(text, relative, root, repo, branch, pages), encoding="utf-8", newline="\n"
        )

    (wiki / "_Sidebar.md").write_text(sidebar(pages), encoding="utf-8", newline="\n")
    (wiki / "_Footer.md").write_text(footer(repo, branch), encoding="utf-8", newline="\n")

    return sorted(pages.values())


def main(argv: list[str]) -> int:
    """Run the synchronization from the command line.

    Args:
        argv: Command line arguments without the program name.

    Returns:
        The process exit code.
    """
    expected = 4
    if len(argv) != expected:
        sys.stderr.write(__doc__ or "")
        return 2

    root, wiki, repo, branch = Path(argv[0]), Path(argv[1]), argv[2], argv[3]
    written = sync(root, wiki, repo, branch)
    sys.stdout.write("\n".join(written) + "\n")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
