# Infrastructure — Graph

Graph construction logic that maps parsed domain objects to Neo4j nodes and relationships.

## Contents (planned)

- Entity-to-node mappers (Host → `:Host`, Connection → `:Connection`)
- Relationship builders (CONNECTED_TO, RESOLVED_TO, DOWNLOADED)
- Batch ingestion pipelines
- Graph schema definitions and indexes

## Rules

- Uses `neo4j/` adapter for persistence
- Consumes domain objects from parsers, not raw log lines
