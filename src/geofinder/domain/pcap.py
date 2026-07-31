"""Domain models for PCAP artifacts."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, Field


class PcapArtifact(BaseModel):
    """A captured PCAP file ready for downstream processing (e.g. Zeek)."""

    path: Path
    lab_name: str
    topology_path: Path
    capture_node: str
    capture_interface: str
    duration_seconds: int
    captured_at: datetime = Field(default_factory=datetime.now)
    byte_size: int | None = None
    zeek_log_dir: Path | None = None

    @property
    def ready_for_zeek(self) -> bool:
        """Whether this artifact exists on disk and can be fed to Zeek."""
        return self.path.exists() and self.path.stat().st_size > 0
