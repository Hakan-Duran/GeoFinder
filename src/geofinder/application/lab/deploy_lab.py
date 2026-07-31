"""Deploy a containerlab topology."""

from __future__ import annotations

from geofinder.domain.lab import LabInfo
from geofinder.interfaces.lab_manager import LabManager
from geofinder.interfaces.topology_registry import TopologyRegistry


class DeployLabUseCase:
    """Deploy a topology by name or path."""

    def __init__(
        self,
        registry: TopologyRegistry,
        lab_manager: LabManager,
    ) -> None:
        self._registry = registry
        self._lab_manager = lab_manager

    def execute(self, name_or_path: str) -> LabInfo:
        topology = self._registry.resolve(name_or_path)
        return self._lab_manager.deploy(topology)
