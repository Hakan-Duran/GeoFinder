"""Tests for containerlab exec command preparation."""

from pathlib import Path

from geofinder.domain.lab import LabState, LabTopology
from geofinder.infrastructure.containerlab.cli_adapter import (
    _build_remote_exec_cmd,
    _container_netns,
    _format_exec_env,
    _node_label_filter,
    _parse_inspect_json,
    _prepare_exec_command,
    _read_lab_name_from_topology,
)


def test_node_label_filter_uses_containerlab_label() -> None:
    assert _node_label_filter("client") == "clab-node-name=client"


def test_container_netns_name() -> None:
    netns = _container_netns("geofinder-basic", "client")
    assert netns == "clab-geofinder-basic-client"


def test_format_exec_env_quotes_values() -> None:
    env = _format_exec_env(
        {
            "GEOFINDER_TRAFFIC_IFACE": "eth1",
            "GEOFINDER_TRAFFIC_DURATION": "30",
        }
    )
    assert "GEOFINDER_TRAFFIC_IFACE=eth1" in env
    assert "GEOFINDER_TRAFFIC_DURATION=30" in env
    assert "sh -c" not in env


def test_build_remote_exec_cmd_uses_env_for_assignments() -> None:
    cmd = _build_remote_exec_cmd(
        "/tmp/geofinder-traffic.sh",
        {
            "GEOFINDER_TRAFFIC_IFACE": "eth1",
            "GEOFINDER_TRAFFIC_DURATION": "0",
        },
    )
    assert cmd == (
        "env GEOFINDER_TRAFFIC_IFACE=eth1 GEOFINDER_TRAFFIC_DURATION=0 "
        "sh /tmp/geofinder-traffic.sh"
    )
    assert cmd.startswith("env ")


def test_build_remote_exec_cmd_without_env() -> None:
    assert _build_remote_exec_cmd("/tmp/geofinder-traffic.sh", None) == (
        "sh /tmp/geofinder-traffic.sh"
    )


def test_read_lab_name_from_topology(tmp_path: Path) -> None:
    topology_file = tmp_path / "basic-network.clab.yml"
    topology_file.write_text(
        "name: geofinder-basic\n"
        "topology:\n"
        "  nodes:\n"
        "    client:\n",
        encoding="utf-8",
    )
    topology = LabTopology(
        name="basic-network",
        path=topology_file,
        source="builtin",
    )
    assert _read_lab_name_from_topology(topology) == "geofinder-basic"


def test_prepare_exec_command_strips_shebang() -> None:
    script = "#!/bin/sh\necho hello\n"
    command = _prepare_exec_command(script)
    assert command.startswith("sh -c ")
    assert "#!/bin/sh" not in command
    assert "echo hello" in command


def test_prepare_exec_command_quotes_special_chars() -> None:
    script = 'echo "Server IP: ${SERVER_IP}"'
    command = _prepare_exec_command(script)
    assert command.startswith("sh -c ")
    assert "Server IP" in command


def test_parse_inspect_json_grouped_by_lab_name() -> None:
    topology = LabTopology(
        name="basic-network",
        path=Path("basic-network.clab.yml"),
        source="builtin",
    )
    payload = {
        "geofinder-basic": [
            {
                "lab_name": "geofinder-basic",
                "name": "clab-geofinder-basic-client",
                "kind": "linux",
                "state": "running",
                "ipv4_address": "172.20.20.2/24",
            },
            {
                "lab_name": "geofinder-basic",
                "name": "clab-geofinder-basic-server",
                "kind": "linux",
                "state": "running",
                "ipv4_address": "172.20.20.3/24",
            },
        ]
    }

    lab_info = _parse_inspect_json(payload, topology)

    assert lab_info.name == "geofinder-basic"
    assert lab_info.state == LabState.RUNNING
    assert len(lab_info.nodes) == 2
    assert lab_info.nodes[0].name == "client"
    assert lab_info.nodes[0].ipv4_address == "172.20.20.2"
