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

    def exec_script(
        self,
        topology: LabTopology,
        node: str,
        script_path: Path,
        *,
        env: dict[str, str] | None = None,
    ) -> str:
        """Execute a shell script inside a lab node."""
        ...
