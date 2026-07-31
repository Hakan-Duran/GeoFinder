# Custom Topologies

Place your own Containerlab topology files here, or register them from anywhere:

```bash
geofinder lab register /path/to/my-lab.clab.yml --description "My custom lab"
```

Registered topologies are copied into this directory and become available to all GeoFinder lab commands.

## Requirements

- Topology files must use the `.clab.yml` extension
- Each topology should include a `name:` field at the top level
- Optional: add a `generate-traffic.sh` script next to the topology for use with `geofinder lab traffic`

## Example

```yaml
name: my-custom-lab

topology:
  nodes:
    host-a:
      kind: linux
      image: ghcr.io/srl-labs/network-multitool
    host-b:
      kind: linux
      image: ghcr.io/srl-labs/network-multitool
  links:
    - endpoints: ["host-a:eth1", "host-b:eth1"]
```

See the [Containerlab documentation](https://containerlab.dev/) for full topology syntax.
