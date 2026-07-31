"""Tests for topology registry."""

from __future__ import annotations

from pathlib import Path

import pytest

from geofinder.config.settings import Settings
from geofinder.core.exceptions import TopologyNotFoundError
from geofinder.infrastructure.containerlab.topology_registry import (
    FilesystemTopologyRegistry,
)


@pytest.fixture
def registry(tmp_path: Path) -> FilesystemTopologyRegistry:
    topo_dir = tmp_path / "topologies"
    custom_dir = topo_dir / "custom"
    builtin_dir = topo_dir / "basic-network"
    builtin_dir.mkdir(parents=True)
    custom_dir.mkdir(parents=True)

    (builtin_dir / "basic-network.clab.yml").write_text("name: basic-network\n")
    (custom_dir / "my-lab.clab.yml").write_text("name: my-lab\n")

    settings = Settings(
        CONTAINERLAB_TOPO_DIR=topo_dir,
        CONTAINERLAB_CUSTOM_TOPO_DIR=custom_dir,
    )
    return FilesystemTopologyRegistry(settings)


def test_list_topologies(registry: FilesystemTopologyRegistry) -> None:
    topologies = registry.list_topologies()
    names = {topology.name for topology in topologies}
    assert names == {"basic-network", "my-lab"}


def test_resolve_by_name(registry: FilesystemTopologyRegistry) -> None:
    topology = registry.resolve("basic-network")
    assert topology.name == "basic-network"
    assert topology.source == "builtin"


def test_resolve_by_path(registry: FilesystemTopologyRegistry, tmp_path: Path) -> None:
    external = tmp_path / "external.clab.yml"
    external.write_text("name: external\n")
    topology = registry.resolve(str(external))
    assert topology.source == "external"


def test_resolve_missing(registry: FilesystemTopologyRegistry) -> None:
    with pytest.raises(TopologyNotFoundError):
        registry.resolve("does-not-exist")


def test_register_custom_topology(
    registry: FilesystemTopologyRegistry,
    tmp_path: Path,
) -> None:
    source = tmp_path / "user-lab.clab.yml"
    source.write_text("name: user-lab\n")
    topology = registry.register_custom_topology(source, description="User lab")
    assert topology.name == "user-lab"
    assert topology.source == "custom"
    assert topology.description == "User lab"
    assert topology.path.exists()
