# Infrastructure — Parser

Zeek log file parsers that transform raw logs into domain objects.

## Contents (planned)

- Base parser protocol and shared parsing utilities
- Per-log parsers: `conn.log`, `dns.log`, `http.log`, `ssl.log`, `files.log`
- TSV/JSON format handling
- Field mapping to domain entities

## Rules

- Parsers produce domain objects, not infrastructure models
- Each log type gets its own parser module
