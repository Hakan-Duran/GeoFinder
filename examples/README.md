# Examples

Sample configurations, topologies, and workflows for learning and testing.

## Containerlab Topologies

See [`topologies/`](topologies/) for network lab definitions:

- **basic-network** — client/server lab with HTTP, ICMP, and DNS traffic
- **custom/** — drop your own `.clab.yml` files here

```bash
geofinder lab list-topologies
geofinder lab deploy basic-network
geofinder lab traffic basic-network
geofinder lab capture basic-network
```

## Planned

- MITRE ATT&CK scenario playbooks
- Sample investigation workflows
- Minimal PCAP processing examples
