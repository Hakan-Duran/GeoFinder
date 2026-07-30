"""PCAP capture via host ip netns exec tcpdump."""

from __future__ import annotations

import threading
from datetime import UTC, datetime
from pathlib import Path

import structlog

from geofinder.config.settings import Settings
from geofinder.core.exceptions import PcapCaptureError
from geofinder.domain.lab import LabTopology
from geofinder.domain.pcap import PcapArtifact
from geofinder.infrastructure.containerlab.cli_adapter import ContainerlabCliAdapter
from geofinder.interfaces.pcap_capturer import PcapCapturer

logger = structlog.get_logger(__name__)


class ContainerlabPcapCapturer:
    """Capture PCAP files from running labs using host tcpdump in netns."""

    def __init__(self, settings: Settings, lab_manager: ContainerlabCliAdapter) -> None:
        self._settings = settings
        self._lab_manager = lab_manager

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
        lab_info = self._lab_manager.inspect(topology)
        if not lab_info.nodes:
            msg = f"Lab '{topology.name}' is not running. Deploy it before capturing."
            raise PcapCaptureError(msg)

        output_dir = self._settings.resolved_pcap_dir
        output_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(tz=UTC).strftime("%Y%m%dT%H%M%SZ")
        filename = output_name or f"{topology.name}-{timestamp}.pcap"
        output_path = output_dir / filename
        traffic_script = topology.path.parent / "generate-traffic.sh"
        source_node = traffic_node or node

        logger.info(
            "capturing_pcap",
            lab=lab_info.name,
            node=node,
            interface=interface,
            duration=duration_seconds,
            with_traffic=with_traffic,
            output=str(output_path),
        )

        traffic_thread: threading.Thread | None = None
        traffic_error: list[Exception] = []

        def _run_traffic() -> None:
            try:
                self._lab_manager.exec_script(
                    topology,
                    source_node,
                    traffic_script,
                    env={
                        "GEOFINDER_TRAFFIC_IFACE": interface,
                        "GEOFINDER_TRAFFIC_DURATION": str(duration_seconds),
                    },
                )
            except Exception as exc:  # noqa: BLE001 - surface background traffic failures
                traffic_error.append(exc)

        if with_traffic:
            traffic_thread = threading.Thread(
                target=_run_traffic,
                daemon=True,
            )
            traffic_thread.start()

        try:
            self._lab_manager.capture_tcpdump(
                lab_info.name,
                node=node,
                interface=interface,
                duration_seconds=duration_seconds,
                output_path=output_path,
            )
        finally:
            if traffic_thread is not None:
                traffic_thread.join(timeout=duration_seconds + 15)

        if traffic_error:
            msg = f"Traffic generation failed during capture: {traffic_error[0]}"
            raise PcapCaptureError(msg) from traffic_error[0]

        if not output_path.exists() or output_path.stat().st_size == 0:
            msg = f"PCAP capture produced no data: {output_path}"
            raise PcapCaptureError(msg)

        byte_size = output_path.stat().st_size

        return PcapArtifact(
            path=output_path,
            lab_name=lab_info.name,
            topology_path=topology.path,
            capture_node=node,
            capture_interface=interface,
            duration_seconds=duration_seconds,
            captured_at=datetime.now(tz=UTC),
            byte_size=byte_size,
        )


def build_pcap_capturer(
    settings: Settings,
    lab_manager: ContainerlabCliAdapter,
) -> PcapCapturer:
    return ContainerlabPcapCapturer(settings, lab_manager)
