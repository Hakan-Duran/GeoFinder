"""Tests for Zeek PCAP processor."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

import pytest

from geofinder.config.settings import Settings
from geofinder.core.exceptions import ZeekProcessingError
from geofinder.domain.pcap import PcapArtifact
from geofinder.infrastructure.zeek.pcap_processor import ZeekPcapProcessor


def _artifact(tmp_path: Path, *, contents: bytes = b"pcap") -> PcapArtifact:
    pcap_file = tmp_path / "capture.pcap"
    pcap_file.write_bytes(contents)
    return PcapArtifact(
        path=pcap_file,
        lab_name="basic-network",
        topology_path=tmp_path / "lab.clab.yml",
        capture_node="client",
        capture_interface="eth1",
        duration_seconds=10,
        captured_at=datetime.now(tz=UTC),
        byte_size=len(contents),
    )


def test_zeek_processor_runs_zeek_and_returns_log_dir(tmp_path: Path) -> None:
    artifact = _artifact(tmp_path)
    settings = Settings(zeek_log_dir=tmp_path / "zeek_logs")

    def fake_run(command: list[str], **kwargs: object) -> CompletedProcess[str]:
        log_dir = Path(command[5].split('"')[1])
        log_dir.mkdir(parents=True, exist_ok=True)
        (log_dir / "conn.log").write_text("#fields\n", encoding="utf-8")
        return CompletedProcess(command, 0, stdout="", stderr="")

    processor = ZeekPcapProcessor(settings)
    with patch(
        "geofinder.infrastructure.zeek.pcap_processor.subprocess.run",
        side_effect=fake_run,
    ):
        log_dir = processor.process(artifact)

    assert log_dir == tmp_path / "zeek_logs" / "capture"
    assert (log_dir / "conn.log").exists()


def test_zeek_processor_rejects_empty_pcap(tmp_path: Path) -> None:
    artifact = _artifact(tmp_path, contents=b"")
    processor = ZeekPcapProcessor(Settings(zeek_log_dir=tmp_path / "zeek_logs"))

    with pytest.raises(ZeekProcessingError, match="not ready for Zeek"):
        processor.process(artifact)


def test_zeek_processor_raises_when_binary_missing(tmp_path: Path) -> None:
    artifact = _artifact(tmp_path)
    processor = ZeekPcapProcessor(
        Settings(zeek_log_dir=tmp_path / "zeek_logs", zeek_binary="missing-zeek"),
    )

    with (
        patch(
            "geofinder.infrastructure.zeek.pcap_processor.subprocess.run",
            side_effect=FileNotFoundError,
        ),
        pytest.raises(ZeekProcessingError, match="not found"),
    ):
        processor.process(artifact)


def test_zeek_processor_raises_when_no_logs_created(tmp_path: Path) -> None:
    artifact = _artifact(tmp_path)
    processor = ZeekPcapProcessor(Settings(zeek_log_dir=tmp_path / "zeek_logs"))

    with (
        patch(
            "geofinder.infrastructure.zeek.pcap_processor.subprocess.run",
            return_value=CompletedProcess(["zeek"], 0, stdout="", stderr=""),
        ),
        pytest.raises(ZeekProcessingError, match="no log files"),
    ):
        processor.process(artifact)
