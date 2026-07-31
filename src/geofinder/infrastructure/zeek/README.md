# Infrastructure — Zeek

Adapter for Zeek network analysis engine integration.

## Implemented

- `pcap_processor.py` — run Zeek against captured PCAP files and write logs under `ZEEK_LOG_DIR`

## Usage

After `geofinder lab capture`, Zeek runs automatically when `ZEEK_AUTO_PROCESS=true` (default).
Logs are written to `data/zeek_logs/<pcap-stem>/` (for example `conn.log`, `dns.log`).

Skip Zeek with:

```bash
geofinder lab capture basic-network --no-zeek
```

## External Dependencies

- Zeek installed on host (`ZEEK_BINARY`, default `zeek`)
