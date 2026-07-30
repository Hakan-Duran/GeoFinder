"""Port for discovering available containerlab topologies."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from geofinder.domain.lab import LabTopology


class TopologyRegistry(Protocol):
    """Discover built-in and user-defined containerlab topologies."""

    def list_topologies(self) -> list[LabTopology]:
        """Return all known topologies."""
        ...

    def resolve(self, name_or_path: str) -> LabTopology:
        """Resolve a topology by name or file path."""
        ...

    def register_custom_topology(
        self,
        path: Path,
        *,
        description: str | None = None,
    ) -> LabTopology:
        """Register a user-provided topology file."""
        ...
