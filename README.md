# GeoFinder

**GeoFinder** is an advanced cyber threat hunting and investigation platform.

It ingests network traffic (PCAP files), processes them with Zeek, parses Zeek logs, and builds a graph-based representation of observed entities and their relationships in Neo4j. The graph is enriched with probabilistic Bayesian inference to estimate compromise likelihood, identify attack paths, correlate events, and assist security analysts.

## Roadmap

| Capability | Status |
|---|---|
| PCAP ingestion | Planned |
| Zeek log parsing | Planned |
| Neo4j graph construction | Planned |
| Bayesian inference | Planned |
| Threat hunting | Planned |
| MITRE ATT&CK mapping | Planned |
| IOC enrichment | Planned |
| Malware infrastructure correlation | Planned |
| Visualization | Planned |
| Containerlab network simulations | In progress |
| Suricata / Sysmon / Sigma / YARA | Future |

## Architecture

GeoFinder follows **Clean Architecture** with **Domain-Driven Design** where appropriate:

```
src/geofinder/
├── core/            Shared primitives, exceptions, types
├── config/          Application configuration (pydantic-settings)
├── domain/          Entities, value objects, domain rules
├── application/     Use cases and orchestration
├── interfaces/      Ports (abstract contracts for adapters)
├── infrastructure/  Adapters (Zeek, Neo4j, parsers, storage)
├── services/        Cross-cutting application/domain services
├── cli/             Command-line interface
└── utils/           Pure utility helpers
```

Dependency flow: **CLI → Application → Domain ← Infrastructure** (via interfaces/ports).

## Technology Stack

- **Python** 3.13+
- **Neo4j** — graph database
- **Zeek** — network analysis
- **Containerlab** — network simulation
- **Docker / Docker Compose** — containerization
- **pytest** — testing
- **Ruff / Black** — linting and formatting
- **mypy** — static type checking
- **structlog** — structured logging
- **pydantic-settings** — configuration

## Getting Started

### Prerequisites

- Python 3.13+
- Docker and Docker Compose (for Neo4j)
- Git

### Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Configuration

```bash
cp .env.example .env
# Edit .env with your settings
```

### Start Neo4j

```bash
docker compose up -d neo4j
```

Neo4j Browser: http://localhost:7474

### Containerlab Labs

Requires [Containerlab](https://containerlab.dev/install/) and Docker.

```bash
# List available topologies
geofinder lab list-topologies

# Deploy built-in client/server lab
geofinder lab deploy basic-network

# Generate traffic between nodes
geofinder lab traffic basic-network

# Capture PCAP and run Zeek automatically
geofinder lab capture basic-network --duration 30

# Skip Zeek processing
geofinder lab capture basic-network --duration 30 --no-zeek

# Register your own topology
geofinder lab register ./my-lab.clab.yml --description "Custom scenario"

# Tear down
geofinder lab destroy basic-network
```

Captured PCAPs are stored in `data/pcaps/` as `PcapArtifact` objects. Zeek logs are written to `data/zeek_logs/<pcap-stem>/` automatically after capture.

### Development

```bash
# Lint
ruff check src tests

# Format
black src tests

# Type check
mypy src

# Test
pytest
```

## Project Layout

| Directory | Purpose |
|---|---|
| `src/geofinder/` | Application source code |
| `tests/` | Unit and integration tests |
| `docs/` | Documentation |
| `scripts/` | Operational and dev scripts |
| `docker/` | Dockerfiles and container configs |
| `examples/` | Sample configs, topologies, workflows |
| `data/` | Local PCAPs, Zeek logs, sample graphs (gitignored) |

## License

Apache License 2.0 — see [LICENSE](LICENSE).
