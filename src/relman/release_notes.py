"""Render release notes grouped by Conventional Commit type."""

from __future__ import annotations

from .commits import Commit
from .logging_config import get_logger

logger = get_logger("release_notes")

# Ordered mapping of commit type -> human-friendly section heading.
SECTION_TITLES: dict[str, str] = {
    "feat": "Features",
    "fix": "Bug Fixes",
    "perf": "Performance",
    "refactor": "Refactoring",
    "docs": "Documentation",
    "build": "Build System",
    "ci": "Continuous Integration",
    "test": "Tests",
    "chore": "Chores",
}

_BREAKING_TITLE = "BREAKING CHANGES"


def group_by_type(commits: list[Commit]) -> dict[str, list[Commit]]:
    """Group commits into ordered sections keyed by section title.

    Breaking changes are surfaced first, followed by the known types in the
    order defined by :data:`SECTION_TITLES`.
    """
    groups: dict[str, list[Commit]] = {}

    breaking = [c for c in commits if c.breaking]
    if breaking:
        groups[_BREAKING_TITLE] = breaking

    for commit_type, title in SECTION_TITLES.items():
        matching = [c for c in commits if c.type == commit_type and not c.breaking]
        if matching:
            groups[title] = matching
    return groups


def _format_line(commit: Commit) -> str:
    scope = f"**{commit.scope}:** " if commit.scope else ""
    return f"- {scope}{commit.description} ({commit.short_sha})"


def render_release_notes(version: str, commits: list[Commit], date: str) -> str:
    """Render Markdown release notes for ``version``.

    Args:
        version: The version string being released (without tag prefix).
        commits: Parsed commits included in this release.
        date: ISO date (``YYYY-MM-DD``) of the release.

    Returns:
        A Markdown document string.
    """
    lines = [f"# Release {version} ({date})", ""]
    groups = group_by_type(commits)
    if not groups:
        lines.append("_No noteworthy changes._")
        return "\n".join(lines) + "\n"

    for title, group in groups.items():
        lines.append(f"## {title}")
        lines.append("")
        lines.extend(_format_line(c) for c in group)
        lines.append("")
    logger.debug("rendered %d sections for %s", len(groups), version)
    return "\n".join(lines).rstrip() + "\n"
