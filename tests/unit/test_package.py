"""Smoke tests for package scaffolding."""

import geofinder


def test_version() -> None:
    assert geofinder.__version__ == "0.1.0"
