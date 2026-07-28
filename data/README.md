# Data

Local runtime data directories. Contents are **gitignored** — only directory structure is tracked.

## Directories

| Directory | Purpose |
|---|---|
| `pcaps/` | Input PCAP/PCAPNG files for processing |
| `zeek_logs/` | Zeek log output from PCAP analysis |
| `sample_graphs/` | Exported graph snapshots for testing |

## Usage

Place PCAP files in `data/pcaps/` and configure paths via `.env` (see `.env.example`).
