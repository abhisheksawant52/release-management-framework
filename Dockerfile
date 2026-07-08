# syntax=docker/dockerfile:1

# ---- Build stage -------------------------------------------------------------
FROM python:3.12-slim AS build

WORKDIR /app

# Install build tooling and produce a wheel for the project.
COPY pyproject.toml README.md ./
COPY src ./src
RUN python -m pip install --upgrade pip build \
    && python -m build --wheel --outdir /dist

# ---- Runtime stage -----------------------------------------------------------
FROM python:3.12-slim AS runtime

# git is required at runtime to read commit history.
RUN apt-get update \
    && apt-get install --no-install-recommends -y git \
    && rm -rf /var/lib/apt/lists/*

# Create an unprivileged user to run the CLI.
RUN groupadd --system relman && useradd --system --gid relman --create-home relman

COPY --from=build /dist/*.whl /tmp/
RUN python -m pip install --no-cache-dir /tmp/*.whl && rm -rf /tmp/*.whl

USER relman
WORKDIR /workspace

ENTRYPOINT ["relman"]
CMD ["--help"]
