"""Domain models for containerlab network labs."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field


class LabState(StrEnum):
    """Lifecycle state of a containerlab deployment."""

    UNKNOWN = "unknown"
    DEPLOYING = "deploying"
    RUNNING = "running"
    STOPPED = "stopped"
    DESTROYED = "destroyed"


class LabNode(BaseModel):
    """A node within a deployed lab topology."""

    name: str
    kind: str
    state: str = "unknown"
    ipv4_address: str | None = None


class LabTopology(BaseModel):
    """Reference to a containerlab topology definition."""

    name: str
    path: Path
    source: str = Field(
        description="Origin of the topology: builtin, custom, or external"
    )
    description: str | None = None


class LabInfo(BaseModel):
    """Runtime information about a deployed lab."""

    name: str
    state: LabState
    topology_path: Path
    nodes: list[LabNode] = Field(default_factory=list)
