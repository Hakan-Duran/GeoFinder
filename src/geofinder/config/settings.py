"""Application settings loaded from environment variables."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def discover_env_files(
    *,
    project_root: Path = PROJECT_ROOT,
    cwd: Path | None = None,
) -> tuple[str, ...]:
    """Load project .env first, then optional cwd .env overrides."""
    working_dir = cwd or Path.cwd()
    candidates = (project_root / ".env", working_dir / ".env")
    return tuple(str(path) for path in candidates if path.is_file())


class Settings(BaseSettings):
    """GeoFinder application settings."""

    model_config = SettingsConfigDict(
        env_file=discover_env_files(),
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    geofinder_env: str = Field(default="development", alias="GEOFINDER_ENV")
    geofinder_log_level: str = Field(default="INFO", alias="GEOFINDER_LOG_LEVEL")

    neo4j_uri: str = Field(default="bolt://localhost:7687", alias="NEO4J_URI")
    neo4j_user: str = Field(default="neo4j", alias="NEO4J_USER")
    neo4j_password: str = Field(default="changeme", alias="NEO4J_PASSWORD")

    zeek_log_dir: Path = Field(default=Path("./data/zeek_logs"), alias="ZEEK_LOG_DIR")
    zeek_pcap_dir: Path = Field(default=Path("./data/pcaps"), alias="ZEEK_PCAP_DIR")
    zeek_binary: str = Field(default="zeek", alias="ZEEK_BINARY")
    zeek_auto_process: bool = Field(default=True, alias="ZEEK_AUTO_PROCESS")

    containerlab_binary: str = Field(default="clab", alias="CONTAINERLAB_BINARY")
    containerlab_topo_dir: Path = Field(
        default=Path("./examples/topologies"),
        alias="CONTAINERLAB_TOPO_DIR",
    )
    containerlab_custom_topo_dir: Path = Field(
        default=Path("./examples/topologies/custom"),
        alias="CONTAINERLAB_CUSTOM_TOPO_DIR",
    )
    containerlab_capture_node: str = Field(
        default="client",
        alias="CONTAINERLAB_CAPTURE_NODE",
    )
    containerlab_capture_interface: str = Field(
        default="eth1",
        alias="CONTAINERLAB_CAPTURE_INTERFACE",
    )

    def resolve_path(self, path: Path) -> Path:
        """Resolve a path relative to the current working directory."""
        if path.is_absolute():
            return path
        return Path.cwd() / path

    @property
    def resolved_topo_dir(self) -> Path:
        return self.resolve_path(self.containerlab_topo_dir)

    @property
    def resolved_custom_topo_dir(self) -> Path:
        return self.resolve_path(self.containerlab_custom_topo_dir)

    @property
    def resolved_pcap_dir(self) -> Path:
        return self.resolve_path(self.zeek_pcap_dir)

    @property
    def resolved_zeek_log_dir(self) -> Path:
        return self.resolve_path(self.zeek_log_dir)
