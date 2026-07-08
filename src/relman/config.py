"""Configuration loading for relman.

Settings are resolved from (in order of increasing precedence): built-in
defaults, a ``.relman.toml`` file in the working directory, and environment
variables prefixed with ``RELMAN_``.
"""

from __future__ import annotations

from pathlib import Path

try:  # Python 3.11+
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - fallback for older runtimes
    import tomli as tomllib  # type: ignore[no-redef]

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_CONFIG_FILE = ".relman.toml"


class Settings(BaseSettings):
    """Runtime configuration for the release workflow.

    Attributes:
        repo_path: Path to the git repository to inspect.
        tag_prefix: Prefix applied to version tags (e.g. ``v1.2.3``).
        initial_version: Version assumed when no tags exist yet.
        changelog_file: Target changelog path, Keep a Changelog format.
        allowed_types: Conventional Commit types recognised by the parser.
        release_branch: Branch treated as the release line.
    """

    model_config = SettingsConfigDict(
        env_prefix="RELMAN_",
        env_file=".env",
        extra="ignore",
    )

    repo_path: Path = Field(default=Path("."))
    tag_prefix: str = Field(default="v")
    initial_version: str = Field(default="0.0.0")
    changelog_file: Path = Field(default=Path("CHANGELOG.md"))
    release_branch: str = Field(default="main")
    allowed_types: list[str] = Field(
        default_factory=lambda: [
            "feat",
            "fix",
            "perf",
            "refactor",
            "docs",
            "test",
            "build",
            "ci",
            "chore",
        ]
    )

    @classmethod
    def load(cls, config_file: str | Path = DEFAULT_CONFIG_FILE) -> "Settings":
        """Load settings, layering values from ``config_file`` when present.

        Args:
            config_file: Path to a TOML file with a ``[relman]`` table.

        Returns:
            A populated :class:`Settings` instance.
        """
        path = Path(config_file)
        file_values: dict[str, object] = {}
        if path.is_file():
            with path.open("rb") as handle:
                data = tomllib.load(handle)
            file_values = data.get("relman", data)
        return cls(**file_values)  # type: ignore[arg-type]
