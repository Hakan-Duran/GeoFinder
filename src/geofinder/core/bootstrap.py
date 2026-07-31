"""Application bootstrap and dependency wiring."""

from __future__ import annotations

from dataclasses import dataclass

from geofinder.application.lab.capture_pcap import CapturePcapUseCase
from geofinder.application.lab.deploy_lab import DeployLabUseCase
from geofinder.application.lab.destroy_lab import DestroyLabUseCase
from geofinder.application.lab.generate_traffic import GenerateTrafficUseCase
from geofinder.application.lab.inspect_lab import InspectLabUseCase
from geofinder.application.lab.list_topologies import ListTopologiesUseCase
from geofinder.application.lab.register_topology import RegisterTopologyUseCase
from geofinder.config.settings import Settings
from geofinder.infrastructure.containerlab.cli_adapter import (
    ContainerlabCliAdapter,
    build_lab_manager,
)
from geofinder.infrastructure.containerlab.pcap_capturer import (
    build_pcap_capturer,
)
from geofinder.infrastructure.containerlab.topology_registry import (
    build_topology_registry,
)
from geofinder.infrastructure.zeek.pcap_processor import build_zeek_pcap_processor
from geofinder.interfaces.lab_manager import LabManager
from geofinder.interfaces.pcap_capturer import PcapCapturer
from geofinder.interfaces.pcap_processor import PcapProcessor
from geofinder.interfaces.topology_registry import TopologyRegistry


@dataclass(frozen=True)
class AppContext:
    """Wired application dependencies."""

    settings: Settings
    topology_registry: TopologyRegistry
    lab_manager: LabManager
    pcap_capturer: PcapCapturer
    pcap_processor: PcapProcessor
    list_topologies: ListTopologiesUseCase
    register_topology: RegisterTopologyUseCase
    deploy_lab: DeployLabUseCase
    destroy_lab: DestroyLabUseCase
    inspect_lab: InspectLabUseCase
    generate_traffic: GenerateTrafficUseCase
    capture_pcap: CapturePcapUseCase


def build_app_context(settings: Settings | None = None) -> AppContext:
    """Construct the application dependency graph."""
    resolved_settings = settings or Settings()
    registry = build_topology_registry(resolved_settings)
    lab_manager = build_lab_manager(resolved_settings)
    assert isinstance(lab_manager, ContainerlabCliAdapter)
    capturer = build_pcap_capturer(resolved_settings, lab_manager)
    processor = build_zeek_pcap_processor(resolved_settings)

    return AppContext(
        settings=resolved_settings,
        topology_registry=registry,
        lab_manager=lab_manager,
        pcap_capturer=capturer,
        pcap_processor=processor,
        list_topologies=ListTopologiesUseCase(registry),
        register_topology=RegisterTopologyUseCase(registry),
        deploy_lab=DeployLabUseCase(registry, lab_manager),
        destroy_lab=DestroyLabUseCase(registry, lab_manager),
        inspect_lab=InspectLabUseCase(registry, lab_manager),
        generate_traffic=GenerateTrafficUseCase(registry, lab_manager),
        capture_pcap=CapturePcapUseCase(
            resolved_settings,
            registry,
            capturer,
            processor,
        ),
    )
