"""Thin wrapper around the local ``git`` executable.

The functions here shell out to git and return plain strings. They are kept
deliberately small so that the domain modules can be unit-tested with fake
commit data without touching a real repository.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from .logging_config import get_logger

logger = get_logger("git")

# Record separator used to split individual commits in ``git log`` output.
_COMMIT_SEP = "\x1e"
# Field separator used within a single commit record.
FIELD_SEP = "\x1f"


def _run(args: list[str], cwd: Path) -> str:
    """Run a git command and return its stripped stdout.

    Args:
        args: Arguments passed after the ``git`` executable.
        cwd: Working directory in which to run git.

    Returns:
        The command's standard output with trailing whitespace removed.
    """
    logger.debug("running git %s", " ".join(args))
    result = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def latest_tag(repo_path: Path, prefix: str = "v") -> str | None:
    """Return the most recent tag matching ``prefix``, or ``None``.

    Args:
        repo_path: Repository to inspect.
        prefix: Tag prefix filter (e.g. ``v``).
    """
    try:
        out = _run(["describe", "--tags", "--abbrev=0", "--match", f"{prefix}*"], repo_path)
    except subprocess.CalledProcessError:
        logger.info("no matching tags found under prefix %r", prefix)
        return None
    return out or None


def raw_log(repo_path: Path, since_ref: str | None = None) -> str:
    """Return raw ``git log`` output using stable field/record separators.

    Args:
        repo_path: Repository to inspect.
        since_ref: When provided, only commits after this ref are returned.
    """
    fmt = f"%H{FIELD_SEP}%s{FIELD_SEP}%b{_COMMIT_SEP}"
    args = ["log", f"--pretty=format:{fmt}"]
    if since_ref:
        args.append(f"{since_ref}..HEAD")
    return _run(args, repo_path)


def split_records(raw: str) -> list[str]:
    """Split raw log output into individual, non-empty commit records."""
    return [chunk for chunk in raw.split(_COMMIT_SEP) if chunk.strip()]
