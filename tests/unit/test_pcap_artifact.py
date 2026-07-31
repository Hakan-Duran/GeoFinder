"""Tests for PCAP artifact domain model."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from geofinder.domain.pcap import PcapArtifact


def test_pcap_artifact_ready_for_zeek(tmp_path: Path) -> None:
    pcap_file = tmp_path / "capture.pcap"
    pcap_file.write_bytes(b"pcap-data")

    artifact = PcapArtifact(
        path=pcap_file,
        lab_name="basic-network",
        topology_path=tmp_path / "basic-network.clab.yml",
        capture_node="client",
        capture_interface="eth1",
        duration_seconds=30,
        captured_at=datetime.now(tz=UTC),
        byte_size=pcap_file.stat().st_size,
    )

    assert artifact.ready_for_zeek is True


def test_pcap_artifact_not_ready_when_missing(tmp_path: Path) -> None:
    artifact = PcapArtifact(
        path=tmp_path / "missing.pcap",
        lab_name="basic-network",
        topology_path=tmp_path / "basic-network.clab.yml",
        capture_node="client",
        capture_interface="eth1",
        duration_seconds=30,
    )

    assert artifact.ready_for_zeek is False
