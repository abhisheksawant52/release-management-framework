"""Smoke tests: the package and CLI import cleanly."""

from __future__ import annotations

import relman
from relman.cli import main


def test_package_exposes_version() -> None:
    assert isinstance(relman.__version__, str)
    assert relman.__version__.count(".") == 2


def test_cli_group_has_expected_commands() -> None:
    expected = {"next-version", "changelog", "release-notes", "bump"}
    assert expected.issubset(set(main.commands))
