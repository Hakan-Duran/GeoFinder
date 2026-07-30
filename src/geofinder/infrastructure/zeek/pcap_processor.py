"""Stub Zeek PCAP processor — integration point for future implementation."""

from __future__ import annotations

from pathlib import Path

from geofinder.domain.pcap import PcapArtifact


class ZeekPcapProcessor:
    """Placeholder for Zeek PCAP processing.

    Will invoke Zeek against captured PCAP files and produce log output
    for the parser pipeline.
    """

    def process(self, artifact: PcapArtifact) -> Path:
        msg = (
            f"Zeek integration not yet implemented. "
            f"PCAP ready at: {artifact.path} "
            f"(ready_for_zeek={artifact.ready_for_zeek})"
        )
        raise NotImplementedError(msg)
