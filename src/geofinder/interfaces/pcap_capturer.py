"""Port for PCAP capture from running labs."""

from __future__ import annotations

from typing import Protocol

from geofinder.domain.lab import LabTopology
from geofinder.domain.pcap import PcapArtifact


class PcapCapturer(Protocol):
    """Capture network traffic from a running containerlab topology."""

    def capture(
        self,
        topology: LabTopology,
        *,
        node: str,
        interface: str,
        duration_seconds: int,
        output_name: str | None = None,
        with_traffic: bool = False,
        traffic_node: str | None = None,
    ) -> PcapArtifact:
        """Capture packets and return a PCAP artifact."""
        ...
