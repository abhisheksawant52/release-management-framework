"""Conventional Commits parsing.

See https://www.conventionalcommits.org/ for the specification this module
implements a pragmatic subset of.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .git import FIELD_SEP, raw_log, split_records
from .logging_config import get_logger

logger = get_logger("commits")

# type(scope)!: description
_HEADER_RE = re.compile(
    r"^(?P<type>[a-zA-Z]+)"
    r"(?:\((?P<scope>[^)]+)\))?"
    r"(?P<breaking>!)?"
    r": (?P<description>.+)$"
)

_BREAKING_BODY_RE = re.compile(r"^BREAKING[ -]CHANGE:", re.MULTILINE)


@dataclass(frozen=True)
class Commit:
    """A single parsed commit.

    Attributes:
        sha: Full commit hash.
        type: Conventional Commit type (e.g. ``feat``), lowercased.
        scope: Optional scope captured from ``type(scope):``.
        description: The commit subject after the type prefix.
        breaking: Whether the commit introduces a breaking change.
        body: The commit body, if any.
    """

    sha: str
    type: str
    scope: str | None
    description: str
    breaking: bool = False
    body: str = ""

    @property
    def short_sha(self) -> str:
        """Return the abbreviated (7-character) commit hash."""
        return self.sha[:7]


@dataclass
class CommitParser:
    """Parse commits from raw records or directly from a repository."""

    known_types: list[str] = field(
        default_factory=lambda: ["feat", "fix", "perf", "refactor", "chore"]
    )

    def parse_record(self, record: str) -> Commit | None:
        """Parse one ``sha<FS>subject<FS>body`` record into a :class:`Commit`.

        Returns:
            A :class:`Commit`, or ``None`` when the subject does not follow
            the Conventional Commits header format.
        """
        parts = record.split(FIELD_SEP)
        sha = parts[0].strip() if parts else ""
        subject = parts[1].strip() if len(parts) > 1 else ""
        body = parts[2].strip() if len(parts) > 2 else ""

        match = _HEADER_RE.match(subject)
        if not match:
            logger.debug("skipping non-conventional subject: %r", subject)
            return None

        breaking = bool(match.group("breaking")) or bool(_BREAKING_BODY_RE.search(body))
        return Commit(
            sha=sha,
            type=match.group("type").lower(),
            scope=match.group("scope"),
            description=match.group("description").strip(),
            breaking=breaking,
            body=body,
        )

    def parse_records(self, records: list[str]) -> list[Commit]:
        """Parse many records, dropping those that are not conventional."""
        commits = [self.parse_record(rec) for rec in records]
        return [c for c in commits if c is not None]

    def parse_repo(self, repo_path: Path, since_ref: str | None = None) -> list[Commit]:
        """Read git history and return parsed commits.

        Args:
            repo_path: Repository to read.
            since_ref: Only include commits after this ref when given.
        """
        raw = raw_log(repo_path, since_ref=since_ref)
        return self.parse_records(split_records(raw))
