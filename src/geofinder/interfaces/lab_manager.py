"""Port for containerlab lifecycle management."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from geofinder.domain.lab import LabInfo, LabTopology


class LabManager(Protocol):
    """Manage containerlab topology deployment and inspection."""

    def deploy(self, topology: LabTopology) -> LabInfo:
        """Deploy a topology and return lab runtime information."""
        ...

    def destroy(self, topology: LabTopology) -> None:
        """Destroy a deployed topology."""
        ...

    def inspect(self, topology: LabTopology) -> LabInfo:
        """Inspect a deployed topology."""
        ...

    def copy_and_run_traffic_generator(
        self,
        topology: LabTopology,
        node: str,
        traffic_script_path: Path,
        *,
        env: dict[str, str] | None = None,
    ) -> str:
        """Copy a traffic generator script into a node and run it."""
        ...
