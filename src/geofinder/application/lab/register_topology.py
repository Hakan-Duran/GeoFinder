"""Register a user-defined topology."""

from __future__ import annotations

from pathlib import Path

from geofinder.domain.lab import LabTopology
from geofinder.interfaces.topology_registry import TopologyRegistry


class RegisterTopologyUseCase:
    """Register a custom topology file for use with GeoFinder."""

    def __init__(self, registry: TopologyRegistry) -> None:
        self._registry = registry

    def execute(self, path: Path, *, description: str | None = None) -> LabTopology:
        return self._registry.register_custom_topology(path, description=description)
