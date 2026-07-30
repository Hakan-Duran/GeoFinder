"""List available containerlab topologies."""

from __future__ import annotations

from geofinder.domain.lab import LabTopology
from geofinder.interfaces.topology_registry import TopologyRegistry


class ListTopologiesUseCase:
    """List built-in and custom topologies."""

    def __init__(self, registry: TopologyRegistry) -> None:
        self._registry = registry

    def execute(self) -> list[LabTopology]:
        return self._registry.list_topologies()
