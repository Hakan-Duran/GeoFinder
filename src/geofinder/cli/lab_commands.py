"""CLI commands for containerlab operations."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import cast

import structlog

from geofinder.core.bootstrap import AppContext
from geofinder.core.exceptions import GeoFinderError

logger = structlog.get_logger(__name__)

LabCommandHandler = Callable[[argparse.Namespace, AppContext], int]


def register_lab_commands(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register lab subcommands."""
    lab_parser = subparsers.add_parser(
        "lab",
        help="Containerlab network lab operations",
    )
    lab_subparsers = lab_parser.add_subparsers(dest="lab_command", required=True)

    list_parser = lab_subparsers.add_parser(
        "list-topologies",
        help="List available topologies",
    )
    list_parser.set_defaults(handler=_handle_list_topologies)

    register_parser = lab_subparsers.add_parser(
        "register",
        help="Register a custom topology file",
    )
    register_parser.add_argument("path", type=Path, help="Path to .clab.yml file")
    register_parser.add_argument("--description", help="Optional topology description")
    register_parser.set_defaults(handler=_handle_register_topology)

    deploy_parser = lab_subparsers.add_parser("deploy", help="Deploy a topology")
    deploy_parser.add_argument("topology", help="Topology name or path to .clab.yml")
    deploy_parser.set_defaults(handler=_handle_deploy)

    destroy_parser = lab_subparsers.add_parser("destroy", help="Destroy a topology")
    destroy_parser.add_argument("topology", help="Topology name or path to .clab.yml")
    destroy_parser.set_defaults(handler=_handle_destroy)

    inspect_parser = lab_subparsers.add_parser("inspect", help="Inspect a topology")
    inspect_parser.add_argument("topology", help="Topology name or path to .clab.yml")
    inspect_parser.set_defaults(handler=_handle_inspect)

    traffic_parser = lab_subparsers.add_parser(
        "traffic",
        help="Generate traffic inside a running lab",
    )
    traffic_parser.add_argument("topology", help="Topology name or path to .clab.yml")
    traffic_parser.add_argument(
        "--node",
        default="client",
        help="Node to run traffic from",
    )
    traffic_parser.add_argument(
        "--script",
        type=Path,
        help="Custom traffic script (default: generate-traffic.sh next to topology)",
    )
    traffic_parser.add_argument(
        "--interface",
        default="eth1",
        help="Data-plane interface for traffic (default: eth1)",
    )
    traffic_parser.add_argument(
        "--duration",
        type=int,
        default=0,
        help="Keep generating traffic for N seconds (0 = single burst)",
    )
    traffic_parser.set_defaults(handler=_handle_traffic)

    capture_parser = lab_subparsers.add_parser(
        "capture",
        help="Capture PCAP from a running lab",
    )
    capture_parser.add_argument("topology", help="Topology name or path to .clab.yml")
    capture_parser.add_argument(
        "--duration",
        type=int,
        default=30,
        help="Capture duration in seconds",
    )
    capture_parser.add_argument("--node", help="Node to capture on")
    capture_parser.add_argument("--interface", help="Interface to capture on")
    capture_parser.add_argument("--output", help="Output PCAP filename")
    capture_parser.add_argument(
        "--with-traffic",
        action="store_true",
        help="Generate traffic on eth1 during capture",
    )
    capture_parser.add_argument(
        "--no-zeek",
        action="store_true",
        help="Skip automatic Zeek processing after capture",
    )
    capture_parser.set_defaults(handler=_handle_capture)


def _handle_list_topologies(args: argparse.Namespace, ctx: AppContext) -> int:
    topologies = ctx.list_topologies.execute()
    if not topologies:
        print("No topologies found.")
        return 0

    for topology in topologies:
        description = topology.description or "No description"
        print(f"{topology.name:20} [{topology.source:8}] {topology.path}")
        print(f"{'':20}  {description}")
    return 0


def _handle_register_topology(args: argparse.Namespace, ctx: AppContext) -> int:
    topology = ctx.register_topology.execute(
        args.path,
        description=args.description,
    )
    print(f"Registered topology '{topology.name}' at {topology.path}")
    return 0


def _handle_deploy(args: argparse.Namespace, ctx: AppContext) -> int:
    lab = ctx.deploy_lab.execute(args.topology)
    print(f"Deployed lab '{lab.name}' ({lab.state.value})")
    for node in lab.nodes:
        ip = node.ipv4_address or "n/a"
        print(f"  - {node.name} ({node.kind}): {node.state}, ip={ip}")
    return 0


def _handle_destroy(args: argparse.Namespace, ctx: AppContext) -> int:
    ctx.destroy_lab.execute(args.topology)
    print(f"Destroyed topology '{args.topology}'")
    return 0


def _handle_inspect(args: argparse.Namespace, ctx: AppContext) -> int:
    lab = ctx.inspect_lab.execute(args.topology)
    print(json.dumps(lab.model_dump(mode="json"), indent=2))
    return 0


def _handle_traffic(args: argparse.Namespace, ctx: AppContext) -> int:
    output = ctx.generate_traffic.execute(
        args.topology,
        node=args.node,
        script_path=args.script,
        interface=args.interface,
        duration_seconds=args.duration,
    )
    if output.strip():
        print(output)
    print("Traffic generation completed.")
    return 0


def _handle_capture(args: argparse.Namespace, ctx: AppContext) -> int:
    artifact = ctx.capture_pcap.execute(
        args.topology,
        duration_seconds=args.duration,
        node=args.node,
        interface=args.interface,
        output_name=args.output,
        with_traffic=args.with_traffic,
        process_with_zeek=not args.no_zeek,
    )
    print(f"Captured PCAP: {artifact.path}")
    print(f"  Size: {artifact.byte_size} bytes")
    print(f"  Ready for Zeek: {artifact.ready_for_zeek}")
    if artifact.zeek_log_dir is not None:
        log_files = sorted(artifact.zeek_log_dir.glob("*.log"))
        print(f"  Zeek logs: {artifact.zeek_log_dir}")
        for log_file in log_files:
            print(f"    - {log_file.name} ({log_file.stat().st_size} bytes)")
    return 0


def run_lab_command(args: argparse.Namespace, ctx: AppContext) -> int:
    """Dispatch a lab subcommand."""
    handler = cast(LabCommandHandler | None, getattr(args, "handler", None))
    if handler is None:
        return 1
    return handler(args, ctx)


def handle_error(exc: GeoFinderError) -> int:
    logger.error("command_failed", error=str(exc))
    print(f"Error: {exc}", file=sys.stderr)
    return 1
