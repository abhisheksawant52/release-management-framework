# Usage

`relman` reads your git history, interprets [Conventional
Commits](https://www.conventionalcommits.org/), and derives everything needed
for a release: the next semantic version, an updated changelog, and grouped
release notes.

## Installation

```bash
pip install -e ".[dev]"   # from a checkout
relman --help
```

## Configuration

Settings resolve from built-in defaults, then a `.relman.toml` file, then
`RELMAN_*` environment variables (highest precedence).

```toml
# .relman.toml
[relman]
tag_prefix = "v"
initial_version = "0.0.0"
changelog_file = "CHANGELOG.md"
release_branch = "main"
```

```bash
# Environment overrides
export RELMAN_TAG_PREFIX="v"
export RELMAN_LOG_LEVEL="DEBUG"
```

Point relman at a different config file with `--config`:

```bash
relman --config ./ci/.relman.toml next-version
```

## How versions are computed

relman inspects every commit since the most recent matching tag and picks the
highest-priority bump:

| Commit signal                         | Bump    |
| ------------------------------------- | ------- |
| `BREAKING CHANGE:` or `type!:`        | major   |
| `feat:`                               | minor   |
| `fix:` / `perf:`                      | patch   |
| anything else (`docs`, `chore`, ...)  | none    |

Pre-1.0.0, a breaking change is intentionally downgraded to a minor bump so the
project does not cross the 1.0.0 stability boundary automatically.

## Subcommands

### `next-version`

Print the next version (with tag prefix) implied by unreleased commits.

```bash
$ relman next-version
v1.4.0
```

### `bump`

Print just the bump level — handy for shell scripting in CI.

```bash
$ relman bump
minor
```

### `changelog`

Render a [Keep a Changelog](https://keepachangelog.com/) entry for the next
version. Use `--dry-run` (default) to preview, or `--write` to update the file
in place.

```bash
$ relman changelog --dry-run
$ relman changelog --write
Updated CHANGELOG.md
```

Override the date when generating deterministic output:

```bash
$ relman changelog --write --release-date 2026-07-08
```

### `release-notes`

Render Markdown release notes grouped by change type. Redirect the output to a
file to attach it to a GitHub Release.

```bash
$ relman release-notes > notes.md
```

## Example CI usage

```bash
VERSION="$(relman next-version)"
relman changelog --write
relman release-notes > release-notes.md
git tag "$VERSION"
```
