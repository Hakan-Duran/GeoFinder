"""Capture PCAP from a running lab."""

from __future__ import annotations

from geofinder.config.settings import Settings
from geofinder.domain.pcap import PcapArtifact
from geofinder.interfaces.pcap_capturer import PcapCapturer
from geofinder.interfaces.pcap_processor import PcapProcessor
from geofinder.interfaces.topology_registry import TopologyRegistry


class CapturePcapUseCase:
    """Capture network traffic from a running lab."""

    def __init__(
        self,
        settings: Settings,
        registry: TopologyRegistry,
        capturer: PcapCapturer,
        processor: PcapProcessor | None = None,
    ) -> None:
        self._settings = settings
        self._registry = registry
        self._capturer = capturer
        self._processor = processor

    def execute(
        self,
        name_or_path: str,
        *,
        duration_seconds: int = 30,
        node: str | None = None,
        interface: str | None = None,
        output_name: str | None = None,
        with_traffic: bool = False,
        traffic_node: str | None = None,
        process_with_zeek: bool | None = None,
    ) -> PcapArtifact:
        topology = self._registry.resolve(name_or_path)
        artifact = self._capturer.capture(
            topology,
            node=node or self._settings.containerlab_capture_node,
            interface=interface or self._settings.containerlab_capture_interface,
            duration_seconds=duration_seconds,
            output_name=output_name,
            with_traffic=with_traffic,
            traffic_node=traffic_node,
        )

        should_process = (
            process_with_zeek
            if process_with_zeek is not None
            else self._settings.zeek_auto_process
        )
        if should_process and self._processor is not None and artifact.ready_for_zeek:
            log_dir = self._processor.process(artifact)
            return artifact.model_copy(update={"zeek_log_dir": log_dir})

        return artifact
