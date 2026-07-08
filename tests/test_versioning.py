"""Unit tests for version computation from fake commits."""

from __future__ import annotations

from relman.commits import Commit
from relman.versioning import Bump, Version, determine_bump, next_version


def _commit(commit_type: str, breaking: bool = False) -> Commit:
    return Commit(
        sha="0" * 40,
        type=commit_type,
        scope=None,
        description="example change",
        breaking=breaking,
    )


def test_feature_triggers_minor_bump() -> None:
    commits = [_commit("fix"), _commit("feat")]
    assert determine_bump(commits) is Bump.MINOR
    assert next_version(Version(1, 2, 3), commits) == Version(1, 3, 0)


def test_fix_only_triggers_patch_bump() -> None:
    commits = [_commit("fix"), _commit("docs")]
    assert determine_bump(commits) is Bump.PATCH
    assert next_version(Version(1, 2, 3), commits) == Version(1, 2, 4)


def test_breaking_change_triggers_major_after_1_0() -> None:
    commits = [_commit("feat", breaking=True)]
    assert determine_bump(commits) is Bump.MAJOR
    assert next_version(Version(1, 0, 0), commits) == Version(2, 0, 0)


def test_pre_1_0_breaking_change_stays_minor() -> None:
    commits = [_commit("feat", breaking=True)]
    assert next_version(Version(0, 4, 1), commits) == Version(0, 5, 0)


def test_no_relevant_commits_keeps_version() -> None:
    commits = [_commit("chore"), _commit("docs")]
    assert determine_bump(commits) is Bump.NONE
    assert next_version(Version(1, 2, 3), commits) == Version(1, 2, 3)


def test_version_parse_strips_prefix() -> None:
    assert Version.parse("v2.5.1") == Version(2, 5, 1)
