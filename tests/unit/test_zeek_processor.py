"""Tests for Zeek PCAP processor stub."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from geofinder.domain.pcap import PcapArtifact
from geofinder.infrastructure.zeek.pcap_processor import ZeekPcapProcessor


def test_zeek_processor_not_implemented(tmp_path: Path) -> None:
    pcap_file = tmp_path / "capture.pcap"
    pcap_file.write_bytes(b"pcap")

    artifact = PcapArtifact(
        path=pcap_file,
        lab_name="basic-network",
        topology_path=tmp_path / "lab.clab.yml",
        capture_node="client",
        capture_interface="eth1",
        duration_seconds=10,
        captured_at=datetime.now(tz=UTC),
    )

    processor = ZeekPcapProcessor()
    with pytest.raises(
        NotImplementedError,
        match="Zeek integration not yet implemented",
    ):
        processor.process(artifact)
