"""Port for PCAP processing (Zeek integration point)."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from geofinder.domain.pcap import PcapArtifact


class PcapProcessor(Protocol):
    """Process PCAP files into analyzable output.

    This is the integration boundary for Zeek. Implementations will invoke
    Zeek against a PCAP artifact and produce log files for parsing.
    """

    def process(self, artifact: PcapArtifact) -> Path:
        """Process a PCAP artifact. Returns the output directory path."""
        ...
