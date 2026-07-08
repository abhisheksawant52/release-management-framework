"""Semantic version computation from Conventional Commits."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .commits import Commit
from .logging_config import get_logger

logger = get_logger("versioning")

# Commit types that, at minimum, trigger a minor bump.
_MINOR_TYPES = {"feat"}
# Commit types that, at minimum, trigger a patch bump.
_PATCH_TYPES = {"fix", "perf"}


class Bump(str, Enum):
    """The kind of version increment implied by a set of commits."""

    MAJOR = "major"
    MINOR = "minor"
    PATCH = "patch"
    NONE = "none"


@dataclass(frozen=True)
class Version:
    """An immutable semantic version triple."""

    major: int
    minor: int
    patch: int

    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"

    @classmethod
    def parse(cls, text: str, tag_prefix: str = "v") -> "Version":
        """Parse ``[prefix]MAJOR.MINOR.PATCH`` into a :class:`Version`.

        Args:
            text: The version string, optionally tag-prefixed.
            tag_prefix: Prefix to strip before parsing.

        Raises:
            ValueError: If the core version is not three dotted integers.
        """
        core = text.strip()
        if tag_prefix and core.startswith(tag_prefix):
            core = core[len(tag_prefix) :]
        # Drop any pre-release/build metadata for the core comparison.
        core = core.split("-", 1)[0].split("+", 1)[0]
        try:
            major, minor, patch = (int(part) for part in core.split("."))
        except ValueError as exc:  # noqa: TRY003
            raise ValueError(f"invalid semantic version: {text!r}") from exc
        return cls(major, minor, patch)

    def apply(self, bump: Bump) -> "Version":
        """Return a new :class:`Version` with ``bump`` applied."""
        if bump is Bump.MAJOR:
            return Version(self.major + 1, 0, 0)
        if bump is Bump.MINOR:
            return Version(self.major, self.minor + 1, 0)
        if bump is Bump.PATCH:
            return Version(self.major, self.minor, self.patch + 1)
        return self


def determine_bump(commits: list[Commit]) -> Bump:
    """Compute the highest-priority bump implied by ``commits``.

    Breaking changes win over features, which win over fixes. Anything else
    yields :attr:`Bump.NONE`.

    Args:
        commits: Parsed Conventional Commits since the last release.
    """
    bump = Bump.NONE
    for commit in commits:
        if commit.breaking:
            return Bump.MAJOR
        if commit.type in _MINOR_TYPES:
            bump = Bump.MINOR
        elif commit.type in _PATCH_TYPES and bump is Bump.NONE:
            bump = Bump.PATCH
    return bump


def next_version(current: Version, commits: list[Commit]) -> Version:
    """Return the next version for ``current`` given ``commits``.

    A special case applies pre-1.0.0: a breaking change bumps the minor
    version rather than crossing the 1.0.0 stability boundary automatically.
    """
    bump = determine_bump(commits)
    if bump is Bump.MAJOR and current.major == 0:
        logger.info("pre-1.0 breaking change: promoting to minor bump")
        bump = Bump.MINOR
    logger.debug("computed bump=%s for current=%s", bump.value, current)
    return current.apply(bump)
