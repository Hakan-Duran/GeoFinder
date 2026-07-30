# Containerlab Topologies

Network lab topologies for GeoFinder. Deploy with the CLI, generate traffic, capture PCAPs, and (future) feed captures into Zeek.

## Built-in Topologies

| Name | Description |
|---|---|
| `basic-network` | Client/server pair with HTTP, ICMP, and DNS traffic |

## Quick Start

```bash
# List available topologies
geofinder lab list-topologies

# Deploy, generate traffic, and capture PCAP
geofinder lab deploy basic-network
geofinder lab traffic basic-network
geofinder lab capture basic-network --duration 30

# Tear down
geofinder lab destroy basic-network
```

## Custom Topologies

Users can create their own labs in two ways:

1. **Drop files** into `examples/topologies/custom/` (any `*.clab.yml`)
2. **Register explicitly** from any path:

```bash
geofinder lab register ./my-lab.clab.yml --description "Red team scenario"
```

## PCAP → Zeek Pipeline (planned)

Captured PCAPs are stored in `data/pcaps/` as `PcapArtifact` objects with metadata. The `PcapProcessor` interface in `interfaces/pcap_processor.py` is the integration point for Zeek — not yet implemented.

## Prerequisites

- [Containerlab](https://containerlab.dev/install/) installed (`clab` on PATH)
- Docker running
- Sufficient privileges for container networking
