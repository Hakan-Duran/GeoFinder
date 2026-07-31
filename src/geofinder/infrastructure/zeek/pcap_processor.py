"""Zeek PCAP processor."""

from __future__ import annotations

import subprocess
from pathlib import Path

import structlog

from geofinder.config.settings import Settings
from geofinder.core.exceptions import ZeekProcessingError
from geofinder.domain.pcap import PcapArtifact
from geofinder.interfaces.pcap_processor import PcapProcessor

logger = structlog.get_logger(__name__)


class ZeekPcapProcessor:
    """Invoke Zeek against captured PCAP files and write logs to disk."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._binary = settings.zeek_binary

    def process(self, artifact: PcapArtifact) -> Path:
        if not artifact.ready_for_zeek:
            msg = f"PCAP artifact is not ready for Zeek processing: {artifact.path}"
            raise ZeekProcessingError(msg)

        output_dir = self._output_dir_for(artifact)
        output_dir.mkdir(parents=True, exist_ok=True)

        command = [
            self._binary,
            "-C",
            "-r",
            str(artifact.path),
            "-e",
            f'redef Log::default_logdir = "{output_dir}";',
        ]
        logger.info(
            "processing_pcap_with_zeek",
            pcap=str(artifact.path),
            output_dir=str(output_dir),
            command=command,
        )

        try:
            result = subprocess.run(
                command,
                check=False,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError as exc:
            msg = (
                f"Zeek binary '{self._binary}' not found. "
                "Install Zeek and ensure it is on PATH."
            )
            raise ZeekProcessingError(msg) from exc

        if result.returncode != 0:
            stderr = result.stderr.strip() or result.stdout.strip()
            msg = f"Zeek processing failed ({' '.join(command)}): {stderr}"
            raise ZeekProcessingError(msg)

        log_files = sorted(output_dir.glob("*.log"))
        if not log_files:
            msg = f"Zeek produced no log files in {output_dir}"
            raise ZeekProcessingError(msg)

        logger.info(
            "zeek_processing_complete",
            output_dir=str(output_dir),
            log_files=[log_file.name for log_file in log_files],
        )
        return output_dir

    def _output_dir_for(self, artifact: PcapArtifact) -> Path:
        base_dir = self._settings.resolved_zeek_log_dir
        return base_dir / artifact.path.stem


def build_zeek_pcap_processor(settings: Settings) -> PcapProcessor:
    return ZeekPcapProcessor(settings)
