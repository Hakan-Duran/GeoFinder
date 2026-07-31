"""GeoFinder command-line interface."""

from __future__ import annotations

import argparse
import sys

from geofinder.cli import lab_commands
from geofinder.core.bootstrap import build_app_context
from geofinder.core.exceptions import GeoFinderError
from geofinder.core.logging import configure_logging


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="geofinder",
        description="GeoFinder — cyber threat hunting and investigation platform",
    )
    parser.add_argument(
        "--log-level",
        default=None,
        help="Log level (DEBUG, INFO, WARNING, ERROR)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)
    lab_commands.register_lab_commands(subparsers)
    return parser


def main(argv: list[str] | None = None) -> None:
    """Entry point for the geofinder CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    ctx = build_app_context()
    log_level = args.log_level or ctx.settings.geofinder_log_level
    configure_logging(log_level)

    try:
        if args.command == "lab":
            exit_code = lab_commands.run_lab_command(args, ctx)
        else:
            parser.error(f"Unknown command: {args.command}")
    except GeoFinderError as exc:
        exit_code = lab_commands.handle_error(exc)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        exit_code = 130

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
