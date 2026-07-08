# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- `relman` CLI with `next-version`, `bump`, `changelog`, and `release-notes`
  subcommands.
- Conventional Commits parser (`commits.py`) with breaking-change detection.
- Semantic version engine (`versioning.py`) including a pre-1.0.0 policy.
- Keep a Changelog generator (`changelog.py`) and grouped release-notes
  renderer (`release_notes.py`).
- Configuration via `.relman.toml` and `RELMAN_*` environment variables.
- Multi-stage Dockerfile, CI pipeline, pre-commit hooks, and open-source
  project files.
