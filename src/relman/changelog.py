"""Generate and update a Keep a Changelog ``CHANGELOG.md``."""

from __future__ import annotations

from pathlib import Path

from .commits import Commit
from .logging_config import get_logger
from .release_notes import group_by_type

logger = get_logger("changelog")

_HEADER = """# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
"""

# Marker after which new version sections are inserted.
_INSERT_ANCHOR = "adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)."


def render_entry(version: str, commits: list[Commit], date: str) -> str:
    """Render a single Keep a Changelog version entry.

    Args:
        version: Version being released.
        commits: Commits included in the entry.
        date: ISO release date.

    Returns:
        A Markdown fragment beginning with ``## [version] - date``.
    """
    lines = [f"## [{version}] - {date}", ""]
    groups = group_by_type(commits)
    if not groups:
        lines.append("### Changed")
        lines.append("")
        lines.append("- Maintenance release with no user-facing changes.")
        return "\n".join(lines) + "\n"

    for title, group in groups.items():
        lines.append(f"### {title}")
        lines.append("")
        for commit in group:
            scope = f"**{commit.scope}:** " if commit.scope else ""
            lines.append(f"- {scope}{commit.description}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def update_changelog(
    path: Path,
    version: str,
    commits: list[Commit],
    date: str,
) -> str:
    """Insert a new version entry at the top of ``path`` and return the result.

    A changelog file is created with the standard header when one does not
    already exist. The new entry is inserted directly below the header, ahead
    of any previous entries.

    Args:
        path: Path to the ``CHANGELOG.md`` file.
        version: Version being released.
        commits: Commits included in this release.
        date: ISO release date.

    Returns:
        The full updated changelog content.
    """
    entry = render_entry(version, commits, date)
    existing = path.read_text(encoding="utf-8") if path.is_file() else _HEADER

    if _INSERT_ANCHOR in existing:
        head, _, tail = existing.partition(_INSERT_ANCHOR)
        head = head + _INSERT_ANCHOR
        updated = f"{head}\n\n{entry}\n{tail.lstrip()}".rstrip() + "\n"
    else:  # pragma: no cover - defensive path for malformed files
        logger.warning("changelog header anchor missing; prepending entry")
        updated = f"{_HEADER}\n{entry}\n{existing}".rstrip() + "\n"

    logger.debug("changelog updated with entry for %s", version)
    return updated
