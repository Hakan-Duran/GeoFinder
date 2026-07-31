"""Destroy a containerlab topology."""

from __future__ import annotations

from geofinder.interfaces.lab_manager import LabManager
from geofinder.interfaces.topology_registry import TopologyRegistry


class DestroyLabUseCase:
    """Destroy a deployed topology."""

    def __init__(
        self,
        registry: TopologyRegistry,
        lab_manager: LabManager,
    ) -> None:
        self._registry = registry
        self._lab_manager = lab_manager

    def execute(self, name_or_path: str) -> None:
        topology = self._registry.resolve(name_or_path)
        self._lab_manager.destroy(topology)
