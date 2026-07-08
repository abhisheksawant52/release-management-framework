"""Command-line entrypoint for ``relman``.

Subcommands:
    next-version   Compute the next semantic version from commit history.
    changelog      Update CHANGELOG.md with a new release entry.
    release-notes  Render Markdown release notes grouped by change type.
    bump           Report the bump level implied by the commits.
"""

from __future__ import annotations

from datetime import date as date_cls
from pathlib import Path

import click

from . import __version__
from .changelog import update_changelog
from .commits import CommitParser
from .config import Settings
from .git import latest_tag
from .logging_config import configure_logging, get_logger
from .release_notes import render_release_notes
from .versioning import Version, determine_bump, next_version

logger = get_logger("cli")


def _load(config_file: str) -> Settings:
    configure_logging()
    return Settings.load(config_file)


def _resolve_current(settings: Settings) -> Version:
    """Return the current version from the latest tag, or the initial version."""
    tag = latest_tag(settings.repo_path, settings.tag_prefix)
    source = tag or settings.initial_version
    return Version.parse(source, settings.tag_prefix)


def _collect_commits(settings: Settings) -> list:
    parser = CommitParser(known_types=settings.allowed_types)
    tag = latest_tag(settings.repo_path, settings.tag_prefix)
    return parser.parse_repo(settings.repo_path, since_ref=tag)


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, prog_name="relman")
@click.option(
    "--config",
    "config_file",
    default=".relman.toml",
    show_default=True,
    help="Path to the relman TOML configuration file.",
)
@click.pass_context
def main(ctx: click.Context, config_file: str) -> None:
    """relman — release automation from Conventional Commits."""
    ctx.ensure_object(dict)
    ctx.obj["config_file"] = config_file


@main.command("next-version")
@click.pass_context
def next_version_cmd(ctx: click.Context) -> None:
    """Print the next semantic version implied by unreleased commits."""
    settings = _load(ctx.obj["config_file"])
    current = _resolve_current(settings)
    commits = _collect_commits(settings)
    upcoming = next_version(current, commits)
    click.echo(f"{settings.tag_prefix}{upcoming}")


@main.command("bump")
@click.pass_context
def bump_cmd(ctx: click.Context) -> None:
    """Print the bump level (major/minor/patch/none) for unreleased commits."""
    settings = _load(ctx.obj["config_file"])
    commits = _collect_commits(settings)
    click.echo(determine_bump(commits).value)


@main.command("changelog")
@click.option("--write/--dry-run", default=False, help="Write changes to disk.")
@click.option("--release-date", default=None, help="Override the release date (YYYY-MM-DD).")
@click.pass_context
def changelog_cmd(ctx: click.Context, write: bool, release_date: str | None) -> None:
    """Update CHANGELOG.md with an entry for the next version."""
    settings = _load(ctx.obj["config_file"])
    current = _resolve_current(settings)
    commits = _collect_commits(settings)
    upcoming = next_version(current, commits)
    when = release_date or date_cls.today().isoformat()

    content = update_changelog(settings.changelog_file, str(upcoming), commits, when)
    if write:
        Path(settings.changelog_file).write_text(content, encoding="utf-8")
        click.echo(f"Updated {settings.changelog_file}")
    else:
        click.echo(content)


@main.command("release-notes")
@click.option("--release-date", default=None, help="Override the release date (YYYY-MM-DD).")
@click.pass_context
def release_notes_cmd(ctx: click.Context, release_date: str | None) -> None:
    """Render Markdown release notes for the next version to stdout."""
    settings = _load(ctx.obj["config_file"])
    current = _resolve_current(settings)
    commits = _collect_commits(settings)
    upcoming = next_version(current, commits)
    when = release_date or date_cls.today().isoformat()
    click.echo(render_release_notes(str(upcoming), commits, when))


if __name__ == "__main__":  # pragma: no cover
    main()
