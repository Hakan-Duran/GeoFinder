"""Generate traffic inside a running lab."""

from __future__ import annotations

from pathlib import Path

from geofinder.interfaces.lab_manager import LabManager
from geofinder.interfaces.topology_registry import TopologyRegistry


class GenerateTrafficUseCase:
    """Run a traffic generation script inside a lab node."""

    def __init__(
        self,
        registry: TopologyRegistry,
        lab_manager: LabManager,
    ) -> None:
        self._registry = registry
        self._lab_manager = lab_manager

    def execute(
        self,
        name_or_path: str,
        *,
        node: str = "client",
        script_path: Path | None = None,
        interface: str = "eth1",
        duration_seconds: int = 0,
    ) -> str:
        topology = self._registry.resolve(name_or_path)
        traffic_script = script_path or topology.path.parent / "generate-traffic.sh"
        env = {
            "GEOFINDER_TRAFFIC_IFACE": interface,
            "GEOFINDER_TRAFFIC_DURATION": str(duration_seconds),
        }
        return self._lab_manager.copy_and_run_traffic_generator(
            topology,
            node,
            traffic_script,
            env=env,
        )
