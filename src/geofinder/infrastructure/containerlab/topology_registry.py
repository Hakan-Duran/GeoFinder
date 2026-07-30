"""Filesystem-based topology discovery."""

from __future__ import annotations

import shutil
from pathlib import Path

from geofinder.config.settings import Settings
from geofinder.core.exceptions import TopologyNotFoundError
from geofinder.domain.lab import LabTopology
from geofinder.interfaces.topology_registry import TopologyRegistry


class FilesystemTopologyRegistry:
    """Discover topologies from builtin and custom directories."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def list_topologies(self) -> list[LabTopology]:
        topologies: list[LabTopology] = []
        topologies.extend(
            self._scan_directory(
                self._settings.resolved_topo_dir,
                "builtin",
                exclude={self._settings.resolved_custom_topo_dir},
            )
        )
        topologies.extend(
            self._scan_directory(self._settings.resolved_custom_topo_dir, "custom")
        )
        return sorted(topologies, key=lambda topo: topo.name)

    def resolve(self, name_or_path: str) -> LabTopology:
        candidate = Path(name_or_path)
        if candidate.exists():
            return self._topology_from_path(candidate.resolve(), source="external")

        matches = [t for t in self.list_topologies() if t.name == name_or_path]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            msg = (
                f"Ambiguous topology name '{name_or_path}'. "
                "Use the full file path instead."
            )
            raise TopologyNotFoundError(msg)

        raise TopologyNotFoundError(f"Topology not found: {name_or_path}")

    def register_custom_topology(
        self,
        path: Path,
        *,
        description: str | None = None,
    ) -> LabTopology:
        source_path = path.resolve()
        if not source_path.exists():
            msg = f"Topology file does not exist: {source_path}"
            raise TopologyNotFoundError(msg)

        custom_dir = self._settings.resolved_custom_topo_dir
        custom_dir.mkdir(parents=True, exist_ok=True)

        destination = custom_dir / source_path.name
        if source_path != destination:
            shutil.copy2(source_path, destination)

        return self._topology_from_path(
            destination,
            source="custom",
            description=description,
        )

    def _scan_directory(
        self,
        directory: Path,
        source: str,
        *,
        exclude: set[Path] | None = None,
    ) -> list[LabTopology]:
        if not directory.exists():
            return []

        excluded = {path.resolve() for path in (exclude or set())}
        topologies: list[LabTopology] = []
        for path in sorted(directory.rglob("*.clab.yml")):
            if not path.is_file():
                continue
            if any(excluded_path in path.parents for excluded_path in excluded):
                continue
            topologies.append(self._topology_from_path(path, source=source))
        return topologies

    def _topology_from_path(
        self,
        path: Path,
        *,
        source: str,
        description: str | None = None,
    ) -> LabTopology:
        if path.name.endswith(".clab.yml"):
            name = path.name.removesuffix(".clab.yml")
        else:
            name = path.stem

        readme = path.parent / "README.md"
        resolved_description = description
        if resolved_description is None and readme.exists():
            first_line = readme.read_text(encoding="utf-8").splitlines()[0].strip("# ")
            resolved_description = first_line or None

        return LabTopology(
            name=name,
            path=path,
            source=source,
            description=resolved_description,
        )


def build_topology_registry(settings: Settings) -> TopologyRegistry:
    return FilesystemTopologyRegistry(settings)
