"""Tests for CLI parser."""

from __future__ import annotations

from geofinder.cli.main import build_parser


def test_lab_list_topologies_parser() -> None:
    parser = build_parser()
    args = parser.parse_args(["lab", "list-topologies"])
    assert args.command == "lab"
    assert args.lab_command == "list-topologies"


def test_lab_deploy_parser() -> None:
    parser = build_parser()
    args = parser.parse_args(["lab", "deploy", "basic-network"])
    assert args.topology == "basic-network"


def test_lab_capture_parser() -> None:
    parser = build_parser()
    args = parser.parse_args(
        ["lab", "capture", "basic-network", "--duration", "15", "--output", "test.pcap"]
    )
    assert args.duration == 15
    assert args.output == "test.pcap"
