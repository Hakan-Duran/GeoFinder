"""Tests for PCAP capture use case."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import Mock

from geofinder.application.lab.capture_pcap import CapturePcapUseCase
from geofinder.config.settings import Settings
from geofinder.domain.lab import LabTopology
from geofinder.domain.pcap import PcapArtifact


def test_capture_pcap_runs_zeek_by_default(tmp_path: Path) -> None:
    topology = LabTopology(
        name="basic-network",
        path=tmp_path / "basic-network.clab.yml",
        source="builtin",
    )
    artifact = PcapArtifact(
        path=tmp_path / "capture.pcap",
        lab_name="geofinder-basic",
        topology_path=topology.path,
        capture_node="client",
        capture_interface="eth1",
        duration_seconds=30,
        captured_at=datetime.now(tz=UTC),
        byte_size=128,
    )
    artifact.path.write_bytes(b"pcap")

    registry = Mock()
    registry.resolve.return_value = topology

    capturer = Mock()
    capturer.capture.return_value = artifact

    processor = Mock()
    processor.process.return_value = tmp_path / "zeek_logs" / "capture"

    use_case = CapturePcapUseCase(
        Settings(zeek_auto_process=True),
        registry,
        capturer,
        processor,
    )
    result = use_case.execute("basic-network")

    processor.process.assert_called_once_with(artifact)
    assert result.zeek_log_dir == tmp_path / "zeek_logs" / "capture"


def test_capture_pcap_can_skip_zeek(tmp_path: Path) -> None:
    topology = LabTopology(
        name="basic-network",
        path=tmp_path / "basic-network.clab.yml",
        source="builtin",
    )
    artifact = PcapArtifact(
        path=tmp_path / "capture.pcap",
        lab_name="geofinder-basic",
        topology_path=topology.path,
        capture_node="client",
        capture_interface="eth1",
        duration_seconds=30,
        captured_at=datetime.now(tz=UTC),
        byte_size=128,
    )
    artifact.path.write_bytes(b"pcap")

    registry = Mock()
    registry.resolve.return_value = topology

    capturer = Mock()
    capturer.capture.return_value = artifact

    processor = Mock()
    use_case = CapturePcapUseCase(
        Settings(zeek_auto_process=True),
        registry,
        capturer,
        processor,
    )
    result = use_case.execute("basic-network", process_with_zeek=False)

    processor.process.assert_not_called()
    assert result.zeek_log_dir is None
