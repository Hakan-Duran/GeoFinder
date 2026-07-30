"""Containerlab CLI adapter."""

from __future__ import annotations

import json
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path

import structlog

from geofinder.config.settings import Settings
from geofinder.core.exceptions import LabError
from geofinder.domain.lab import LabInfo, LabNode, LabState, LabTopology
from geofinder.interfaces.lab_manager import LabManager

logger = structlog.get_logger(__name__)


def _node_label_filter(node: str) -> str:
    """Build containerlab label filter for a topology node name."""
    return f"clab-node-name={node}"


def _prepare_exec_command(script_content: str) -> str:
    """Build a single shell command string for clab exec --cmd."""
    lines = script_content.splitlines()
    if lines and lines[0].startswith("#!"):
        lines = lines[1:]
    script_body = "\n".join(lines).strip()
    return f"sh -c {shlex.quote(script_body)}"


@dataclass(frozen=True)
class _CommandResult:
    stdout: str
    stderr: str
    returncode: int


def _read_lab_name_from_topology(topology: LabTopology) -> str:
    """Read the lab name from a containerlab topology file."""
    for line in topology.path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("name:"):
            return stripped.split(":", 1)[1].strip()
    return topology.name


def _format_exec_env(env: dict[str, str] | None) -> str:
    if not env:
        return ""
    return " ".join(f"{key}={shlex.quote(value)}" for key, value in env.items())


def _build_remote_exec_cmd(remote_path: str, env: dict[str, str] | None) -> str:
    """Build a clab exec --cmd string that works without a login shell."""
    if not env:
        return f"sh {remote_path}"
    env_prefix = _format_exec_env(env)
    return f"env {env_prefix} sh {remote_path}".strip()


def _container_netns(lab_name: str, node: str) -> str:
    """Build the network namespace name for a containerlab node."""
    return f"clab-{lab_name}-{node}"


def _short_node_name(container_name: str, lab_name: str) -> str:
    prefix = f"clab-{lab_name}-"
    if container_name.startswith(prefix):
        return container_name.removeprefix(prefix)
    return container_name


def _parse_inspect_json(payload: dict[str, object], topology: LabTopology) -> LabInfo:
    """Parse containerlab inspect JSON grouped by lab name."""
    lab_name = topology.name
    node_records: list[dict[str, object]] = []

    nodes_field = payload.get("nodes")
    if isinstance(nodes_field, list):
        node_records = [record for record in nodes_field if isinstance(record, dict)]
        name_field = payload.get("name")
        if isinstance(name_field, str):
            lab_name = name_field
    else:
        for candidate_lab_name, records in payload.items():
            if not isinstance(records, list) or not records:
                continue
            lab_name = str(candidate_lab_name)
            node_records = [record for record in records if isinstance(record, dict)]
            break

    nodes = [
        LabNode(
            name=_short_node_name(str(record.get("name", "")), lab_name),
            kind=str(record.get("kind", "unknown")),
            state=str(record.get("state", "unknown")),
            ipv4_address=_extract_ipv4(record),
        )
        for record in node_records
    ]

    state = LabState.RUNNING if nodes else LabState.UNKNOWN
    return LabInfo(
        name=lab_name,
        state=state,
        topology_path=topology.path,
        nodes=nodes,
    )


class ContainerlabCliAdapter:
    """Execute containerlab CLI commands."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._binary = settings.containerlab_binary

    def deploy(self, topology: LabTopology) -> LabInfo:
        logger.info("deploying_lab", lab=topology.name, path=str(topology.path))
        self._run(["deploy", "-t", str(topology.path)])
        return self.inspect(topology)

    def destroy(self, topology: LabTopology) -> None:
        logger.info("destroying_lab", lab=topology.name, path=str(topology.path))
        self._run(["destroy", "-t", str(topology.path), "--cleanup"])

    def inspect(self, topology: LabTopology) -> LabInfo:
        result = self._run_result(
            ["inspect", "-t", str(topology.path), "--format", "json"],
        )

        if result.returncode != 0:
            stderr = result.stderr.strip()
            if "permission denied" in stderr.lower():
                msg = (
                    "Cannot access Docker while inspecting the lab. "
                    "Run with sudo or add your user to the docker group."
                )
                raise LabError(msg)
            if not result.stdout.strip():
                return LabInfo(
                    name=topology.name,
                    state=LabState.UNKNOWN,
                    topology_path=topology.path,
                )

        if not result.stdout.strip():
            return LabInfo(
                name=topology.name,
                state=LabState.UNKNOWN,
                topology_path=topology.path,
            )

        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            msg = f"Failed to parse containerlab inspect output: {exc}"
            raise LabError(msg) from exc

        if not isinstance(payload, dict):
            msg = "Unexpected containerlab inspect JSON format"
            raise LabError(msg)

        lab_info = _parse_inspect_json(payload, topology)
        return lab_info

    def exec_script(
        self,
        topology: LabTopology,
        node: str,
        script_path: Path,
        *,
        env: dict[str, str] | None = None,
    ) -> str:
        if not script_path.exists():
            msg = f"Script not found: {script_path}"
            raise LabError(msg)

        lab_name = _read_lab_name_from_topology(topology)
        container = _container_netns(lab_name, node)
        remote_path = "/tmp/geofinder-traffic.sh"
        copy_result = subprocess.run(
            ["docker", "cp", str(script_path), f"{container}:{remote_path}"],
            check=False,
            capture_output=True,
            text=True,
        )
        if copy_result.returncode != 0:
            stderr = copy_result.stderr.strip() or copy_result.stdout.strip()
            msg = f"Failed to copy traffic script to {container}: {stderr}"
            raise LabError(msg)

        exec_cmd = _build_remote_exec_cmd(remote_path, env)
        label_filter = _node_label_filter(node)
        exec_args = [
            "exec",
            "-t",
            str(topology.path),
            "--label",
            label_filter,
            "--cmd",
            exec_cmd,
        ]
        return self._run(exec_args)

    def capture_tcpdump(
        self,
        lab_name: str,
        *,
        node: str,
        interface: str,
        duration_seconds: int,
        output_path: Path,
    ) -> None:
        """Capture packets from a running lab node via ip netns exec."""
        netns = _container_netns(lab_name, node)
        command = [
            "timeout",
            str(duration_seconds),
            "ip",
            "netns",
            "exec",
            netns,
            "tcpdump",
            "-nn",
            "-U",
            "-i",
            interface,
            "-w",
            str(output_path),
        ]
        try:
            result = subprocess.run(
                command,
                check=False,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError as exc:
            msg = (
                "Host tools 'timeout', 'ip', or 'tcpdump' not found. "
                "Install iproute and tcpdump on the host."
            )
            raise LabError(msg) from exc

        if result.returncode not in {0, 124}:
            stderr = result.stderr.strip() or result.stdout.strip()
            msg = f"PCAP capture failed ({' '.join(command)}): {stderr}"
            raise LabError(msg)

        if "0 packets captured" in result.stderr:
            msg = (
                f"PCAP capture recorded 0 packets on {interface}. "
                "Ensure traffic is running on the data interface during capture."
            )
            raise LabError(msg)

    def run_command(
        self,
        args: list[str],
        *,
        check: bool = True,
        input_text: str | None = None,
    ) -> str:
        """Run an arbitrary containerlab command."""
        return self._run(args, check=check, input_text=input_text)

    def _run(
        self,
        args: list[str],
        *,
        check: bool = True,
        input_text: str | None = None,
    ) -> str:
        result = self._run_result(args, input_text=input_text)
        if (
            check
            and result.returncode == 0
            and args
            and args[0] == "exec"
            and "Failed to execute command" in result.stderr
        ):
            command = [self._binary, *args]
            stderr = result.stderr.strip() or result.stdout.strip()
            msg = f"Containerlab command failed ({' '.join(command)}): {stderr}"
            raise LabError(msg)
        if check and result.returncode != 0:
            command = [self._binary, *args]
            stderr = result.stderr.strip() or result.stdout.strip()
            msg = f"Containerlab command failed ({' '.join(command)}): {stderr}"
            raise LabError(msg)
        return result.stdout

    def _run_result(
        self,
        args: list[str],
        *,
        input_text: str | None = None,
    ) -> _CommandResult:
        command = [self._binary, *args]
        logger.debug("running_containerlab", command=command)
        try:
            result = subprocess.run(
                command,
                check=False,
                capture_output=True,
                text=True,
                input=input_text,
            )
        except FileNotFoundError as exc:
            msg = (
                f"Containerlab binary '{self._binary}' not found. "
                "Install containerlab and ensure it is on PATH."
            )
            raise LabError(msg) from exc

        return _CommandResult(
            stdout=result.stdout,
            stderr=result.stderr,
            returncode=result.returncode,
        )


def _extract_ipv4(node: dict[str, object]) -> str | None:
    raw = node.get("ipv4_address")
    if isinstance(raw, str):
        return raw.split("/")[0]
    if isinstance(raw, list):
        for value in raw:
            if isinstance(value, str):
                return value.split("/")[0]
    return None


def build_lab_manager(settings: Settings) -> LabManager:
    return ContainerlabCliAdapter(settings)
