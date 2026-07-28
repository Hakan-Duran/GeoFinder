# CLI

Command-line interface for GeoFinder operations.

## Contents (planned)

- `geofinder ingest <pcap>` — ingest and process PCAP files
- `geofinder parse <logs>` — parse existing Zeek logs
- `geofinder graph build` — construct Neo4j graph from parsed data
- `geofinder hunt` — run threat hunting queries
- `geofinder lab deploy` — deploy Containerlab topologies

## Rules

- CLI is a thin layer — delegates to `application/` use cases
- Uses `structlog` for structured output
- Argument parsing via `argparse` or `typer` (TBD)
