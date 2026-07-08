# release-management-framework

> Release automation for Conventional Commits — semantic versioning, changelog
> generation, and grouped release notes, delivered as a single `relman` CLI.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/abhisheksawant52/release-management-framework/ci.yml?branch=main&label=CI)](../../actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196.svg)](https://www.conventionalcommits.org/)

## Overview

`release-management-framework` is a lightweight, dependency-conscious toolkit
that removes the guesswork from cutting a release. It reads your git history,
interprets [Conventional Commits](https://www.conventionalcommits.org/), and
produces the three artifacts every release needs: the **next semantic
version**, an updated **CHANGELOG.md**, and human-readable **release notes**
grouped by change type.

It is aimed at teams who want deterministic, policy-driven releases without
wiring together several bespoke scripts. Rather than relying on manually bumped
version files, `relman` derives the version from the commits themselves: a
`feat:` implies a minor bump, a `fix:` implies a patch, and a breaking change
implies a major bump (with a sensible pre-1.0.0 exception).

Everything ships behind one Click-based CLI — `relman` — so it slots naturally
into a Makefile target, a pre-release hook, or a GitHub Actions job.

## Architecture

```mermaid
flowchart LR
    A[Git history<br/>tags + commits] --> B[Commit parser<br/>commits.py]
    B --> C[Version calculator<br/>versioning.py]
    C --> D{Release artifacts}
    D --> E[CHANGELOG.md<br/>changelog.py]
    D --> F[Release notes<br/>release_notes.py]
    E --> G[Tag + GitHub Release]
    F --> G
    H[.relman.toml / RELMAN_*<br/>config.py] -.-> B
    H -.-> C
```

**Components**

- **`git.py`** — thin wrapper around the `git` executable (latest tag, raw log).
- **`commits.py`** — parses raw log records into typed `Commit` objects.
- **`versioning.py`** — maps commit types to a `Bump` and computes the next
  `Version`.
- **`changelog.py`** — renders and inserts Keep a Changelog entries.
- **`release_notes.py`** — renders Markdown notes grouped by change type.
- **`config.py`** — pydantic-settings configuration from `.relman.toml` / env.
- **`cli.py`** — the Click entrypoint exposing all subcommands.

## Features

- Conventional Commits parsing with scope and breaking-change detection.
- Semantic version computation with a configurable tag prefix.
- Pre-1.0.0 policy that keeps breaking changes at a minor bump.
- Keep a Changelog generation with in-place updates or dry-run preview.
- Release notes grouped into Features, Bug Fixes, Performance, and more.
- Configuration via `.relman.toml` or `RELMAN_*` environment variables.
- Zero-network unit tests using fake commit fixtures.
- Multi-stage, non-root Docker image with `relman` as the entrypoint.

## Tech Stack

- **Language:** Python 3.11+
- **CLI:** [Click](https://click.palletsprojects.com/)
- **Config:** [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- **Versioning:** [`packaging`](https://packaging.pypa.io/) semantics
- **Quality:** ruff, black, pytest, pre-commit
- **Packaging:** PEP 621 `pyproject.toml`, multi-stage Docker

## Getting Started

### Prerequisites

- Python 3.11 or 3.12
- `git` available on `PATH`
- (optional) Docker, to run the containerized CLI

### Install

```bash
git clone https://github.com/abhisheksawant52/release-management-framework.git
cd release-management-framework
make install        # pip install -e ".[dev]"
```

### Configure

Create a `.relman.toml` (an example ships in the repo root):

```toml
[relman]
tag_prefix = "v"
initial_version = "0.0.0"
changelog_file = "CHANGELOG.md"
release_branch = "main"
```

### Run

```bash
relman --help
relman next-version           # e.g. v1.4.0
relman bump                   # e.g. minor
relman changelog --dry-run    # preview the new changelog entry
relman changelog --write      # update CHANGELOG.md in place
relman release-notes          # print grouped release notes
```

See [docs/usage.md](docs/usage.md) for the full walkthrough.

### Docker

```bash
make docker                                   # build relman:local
docker run --rm -v "$PWD:/workspace" relman:local next-version
```

## Project Structure

```text
release-management-framework/
├── src/relman/
│   ├── __init__.py          # package metadata / version
│   ├── cli.py               # Click entrypoint + subcommands
│   ├── config.py            # pydantic-settings configuration
│   ├── logging_config.py    # logging setup
│   ├── git.py               # git executable wrapper
│   ├── commits.py           # Conventional Commits parser
│   ├── versioning.py        # semantic version engine
│   ├── changelog.py         # Keep a Changelog generator
│   └── release_notes.py     # grouped release-notes renderer
├── tests/                   # pytest suite (import + versioning)
├── docs/usage.md            # CLI walkthrough
├── .relman.toml             # example configuration
├── Dockerfile               # multi-stage, non-root image
├── Makefile                 # help/install/lint/test/build/docker/clean
├── pyproject.toml           # PEP 621 metadata + tooling config
└── .github/workflows/ci.yml # lint, test matrix, docker build
```

## Configuration

All settings are optional; defaults are shown below. Any key can be overridden
by an environment variable using the `RELMAN_` prefix (e.g. `RELMAN_TAG_PREFIX`).

| Setting            | Env var                  | Default            | Description                          |
| ------------------ | ------------------------ | ------------------ | ------------------------------------ |
| `repo_path`        | `RELMAN_REPO_PATH`       | `.`                | Repository to inspect.               |
| `tag_prefix`       | `RELMAN_TAG_PREFIX`      | `v`                | Prefix applied to version tags.      |
| `initial_version`  | `RELMAN_INITIAL_VERSION` | `0.0.0`            | Version assumed when no tags exist.  |
| `changelog_file`   | `RELMAN_CHANGELOG_FILE`  | `CHANGELOG.md`     | Target changelog path.               |
| `release_branch`   | `RELMAN_RELEASE_BRANCH`  | `main`             | Branch treated as the release line.  |
| `allowed_types`    | `RELMAN_ALLOWED_TYPES`   | see `.relman.toml` | Recognized commit types.             |
| (logging)          | `RELMAN_LOG_LEVEL`       | `INFO`             | Log verbosity.                       |

## Deployment

`relman` is distributed as a Python package and a container image:

- **Install:** `pip install -e .` then invoke `relman`.
- **Container:** the multi-stage [`Dockerfile`](Dockerfile) builds a wheel and
  installs it into a slim, non-root runtime image with `git` available. Mount
  your repository at `/workspace` and run `relman <subcommand>`.
- **CI:** the [CI workflow](.github/workflows/ci.yml) lints, runs the test
  matrix on 3.11/3.12, and validates the Docker build on every push and PR.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and
our [Code of Conduct](CODE_OF_CONDUCT.md). Commits should follow the
Conventional Commits format so `relman` can version this project too.

## Security

Please review our [Security Policy](SECURITY.md) for how to report
vulnerabilities responsibly.

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Abhishek Sawant.
