"""Tests for application settings."""

from __future__ import annotations

import os
from pathlib import Path

from geofinder.config.settings import PROJECT_ROOT, Settings, discover_env_files


def test_discover_env_files_prefers_project_root(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    project_root.mkdir()
    cwd = tmp_path / "cwd"
    cwd.mkdir()

    (project_root / ".env").write_text("PROJECT=1\n", encoding="utf-8")
    (cwd / ".env").write_text("CWD=1\n", encoding="utf-8")

    env_files = discover_env_files(project_root=project_root, cwd=cwd)
    assert env_files == (str(project_root / ".env"), str(cwd / ".env"))


def test_settings_loads_values_from_env_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("ZEEK_BINARY=custom-zeek\n", encoding="utf-8")

    settings = Settings(_env_file=env_file)
    assert settings.zeek_binary == "custom-zeek"


def test_settings_loads_project_env_when_cwd_differs(tmp_path: Path) -> None:
    env_path = PROJECT_ROOT / ".env"
    if not env_path.is_file():
        return

    original_cwd = Path.cwd()
    os.chdir(tmp_path)
    try:
        settings = Settings()
    finally:
        os.chdir(original_cwd)

    assert settings.geofinder_env == "development"
