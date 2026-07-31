# Infrastructure — Containerlab

Adapter for Containerlab network topology simulation.

## Implemented

- `cli_adapter.py` — deploy, destroy, inspect, traffic generation, tcpdump via `clab` CLI
- `topology_registry.py` — discover built-in and user-defined topologies
- `pcap_capturer.py` — capture PCAP files from running labs

## Integration Points

| Interface | Implementation | Status |
|---|---|---|
| `LabManager` | `ContainerlabCliAdapter` | Implemented |
| `TopologyRegistry` | `FilesystemTopologyRegistry` | Implemented |
| `PcapCapturer` | `ContainerlabPcapCapturer` | Implemented |
| `PcapProcessor` | `ZeekPcapProcessor` (in `zeek/`) | Implemented |

## External Dependencies

- Containerlab CLI (`clab`)
- Docker

## Example Topologies

See `examples/topologies/` for built-in labs and custom topology registration.
