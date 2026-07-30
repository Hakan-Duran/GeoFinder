# Basic Network Lab

Two Linux nodes (`client` and `server`) connected point-to-point. The server runs a simple HTTP service; the client generates ICMP, HTTP, and DNS traffic.

## Topology

```
  client (eth1 10.0.0.1) ---- (eth1 10.0.0.2) server
                                              |
                                         HTTP :8080
```

## Usage

```bash
# Deploy the lab
geofinder lab deploy basic-network

# Generate traffic
geofinder lab traffic basic-network

# Capture PCAP (generates traffic on eth1 automatically)
geofinder lab capture basic-network --duration 30 --with-traffic

# Or manually: traffic must use eth1 (not management eth0)
geofinder lab traffic basic-network --interface eth1 --duration 30

# Inspect lab state
geofinder lab inspect basic-network

# Destroy when done
geofinder lab destroy basic-network
```

Captured PCAPs are written to `data/pcaps/` and are ready for future Zeek processing.
