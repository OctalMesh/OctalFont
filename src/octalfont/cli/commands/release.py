"""``octalfont release ...``."""

from __future__ import annotations

import argparse
import sys
from abc import abstractmethod
from pathlib import Path

from ...release import ReleaseError, ReleaseService
from ...release.versions import BUMPS
from ...ui import Reporter
from .base import Command, CommandGroup


class ReleaseSubcommand(Command):
    """A command working on the repository's release state."""

    def run(self, args: argparse.Namespace, ui: Reporter) -> int:
        """Locate the repository and delegate to ``execute``."""
        root = Path(args.project).resolve()
        root = root.parent.parent if root.is_file() else root

        return self.execute(ReleaseService(root), args, ui)

    @abstractmethod
    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Execute.

        Args:
            service: Release operations.
            args: Parsed arguments.
            ui: Output.

        Returns:
            The exit code.
        """


class AddCommand(ReleaseSubcommand):
    """Write a changeset, asking for anything not given."""

    name = "add"
    help = "write a new changeset"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare the changeset options."""
        parser.add_argument("--bump", choices=BUMPS)
        parser.add_argument("-m", "--message", help="one-line summary for the changelog")
        parser.add_argument("--empty", action="store_true", help="empty changeset: no version bump, no changelog entry")
        parser.add_argument("--name", help="file name without .md (default: random)")

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Create the file and print its path."""
        if args.empty:
            path = service.changesets.add(None, name=args.name)
        else:
            bump, summary = self._collect(service, args, ui)
            path = service.changesets.add(bump, summary, name=args.name)

        ui.value(path.relative_to(service.root).as_posix())

        return 0

    @staticmethod
    def _collect(service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> tuple[str, str]:
        scheme = service.cfg.scheme
        bump, summary = args.bump, args.message

        if not bump or not summary:
            if not sys.stdin.isatty():
                raise ReleaseError("--bump and --message are required when not running in a terminal")

            bump = bump or ui.ask("Bump level", scheme.allowed_bumps)
            summary = summary or ui.ask("Summary (one line, shown in the changelog)")

        return scheme.normalize_bump(bump), summary


class StatusCommand(ReleaseSubcommand):
    """List what is waiting for release."""

    name = "status"
    help = "list pending changesets and the resulting version"

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Show changesets and the next version."""
        pending = service.changesets.pending()
        upcoming = service.next_version() if pending else None
        current = service.version_file.read() if upcoming else None
        ui.changesets(pending, current, upcoming)

        return 0


class VersionCommand(ReleaseSubcommand):
    """Apply the pending changesets."""

    name = "version"
    help = "consume changesets: bump version, update the changelog"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare ``--dry-run``."""
        parser.add_argument("--dry-run", action="store_true", help="print the next version without writing anything")

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Print the new version."""
        ui.value(service.apply_version(dry_run=args.dry_run))

        return 0


class NextCommand(ReleaseSubcommand):
    """Preview the next version."""

    name = "next"
    help = "print the version the pending changesets would produce"

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Print it, or an empty line."""
        ui.value(service.next_version() or "")

        return 0


class CurrentCommand(ReleaseSubcommand):
    """Show the version."""

    name = "current"
    help = "print the version in the version file"

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Print it."""
        ui.value(service.version_file.read())

        return 0


class VerifyCommand(ReleaseSubcommand):
    """Release gate."""

    name = "verify"
    help = "release gate: version moved forward and is documented"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare ``--base`` and ``--github``."""
        parser.add_argument("--base", help="ref of the last release (default: origin/<releaseBranch>)")
        parser.add_argument("--github", action="store_true", help="emit ::error:: annotations")

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Exit code 1 if the release is not ready."""
        problems = service.verify(args.base or f"origin/{service.cfg.release_branch}")

        for problem in problems:
            ui.problem(problem, args.github)

        if not problems:
            ui.success(f"OK: {service.version_file.read()} is ready to release")

        return 1 if problems else 0


class PullRequestCommand(ReleaseSubcommand):
    """Changeset gate of pull requests."""

    name = "check"
    help = "PR gate: release-relevant changes need a changeset"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare the refs."""
        parser.add_argument("--base", help="ref of the target branch (default: origin/<baseBranch>)")
        parser.add_argument("--head", default="HEAD")
        parser.add_argument("--github", action="store_true", help="emit ::error:: annotations")

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Exit code 1 if a changeset is missing."""
        problem = service.check_pull_request(args.base or f"origin/{service.cfg.base_branch}", args.head)

        if problem:
            ui.problem(problem, args.github)
            return 1

        ui.success("OK: changeset requirements satisfied")

        return 0


class NotesCommand(ReleaseSubcommand):
    """Release notes."""

    name = "notes"
    help = "print the changelog section of a version"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare the version."""
        parser.add_argument("version", nargs="?")

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Print the section."""
        version = args.version or service.version_file.read()
        ui.value(service.changelog.section(version) or f"_No changelog entries found for {version}._")

        return 0


class PreviousCommand(ReleaseSubcommand):
    """Earlier release tag."""

    name = "previous"
    help = "print the highest released tag below VERSION"

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        """Declare the version."""
        parser.add_argument("version")

    def execute(self, service: ReleaseService, args: argparse.Namespace, ui: Reporter) -> int:
        """Print the tag, or an empty line."""
        ui.value(service.previous_tag(args.version) or "")

        return 0


class ReleaseCommand(CommandGroup):
    """``octalfont release``."""

    name = "release"
    help = "changesets, versioning and release gates"
    commands = (
        AddCommand(),
        StatusCommand(),
        VersionCommand(),
        NextCommand(),
        CurrentCommand(),
        VerifyCommand(),
        PullRequestCommand(),
        NotesCommand(),
        PreviousCommand(),
    )
