"""Logging configuration for relman."""

from __future__ import annotations

import logging
import os

_CONFIGURED = False


def configure_logging(level: str | None = None) -> None:
    """Configure root logging once, using ``RELMAN_LOG_LEVEL`` as a fallback.

    Args:
        level: Explicit log level name (e.g. ``"DEBUG"``). When omitted, the
            ``RELMAN_LOG_LEVEL`` environment variable is used, defaulting to
            ``"INFO"``.
    """
    global _CONFIGURED
    if _CONFIGURED:
        return

    resolved = (level or os.environ.get("RELMAN_LOG_LEVEL", "INFO")).upper()
    logging.basicConfig(
        level=resolved,
        format="%(levelname)s %(name)s: %(message)s",
    )
    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a namespaced logger for the given module name."""
    return logging.getLogger(f"relman.{name}")
