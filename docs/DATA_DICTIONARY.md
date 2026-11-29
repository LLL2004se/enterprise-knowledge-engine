# Data Dictionary

## Entities

| Entity | ID format | Example | Meaning |
|---|---|---|---|
| Service | `SVC-NNN` | `SVC-002` | Independently operated application service |
| Team | `TEAM-NN` | `TEAM-02` | Accountable owning team |
| Incident | `INC-NNNN` | `INC-1001` | Operational incident affecting one or more services |

## Relationships

| Relation | Direction | Meaning | Provenance |
|---|---|---|---|
| `OWNED_BY` | Service → Team | Team accountable for the service | Service catalog document |
| `DEPENDS_ON` | Service → Service | Upstream dependency | Service catalog document |
| `AFFECTED` | Incident → Service | Service affected by an incident | Incident note |

## Document metadata

- `document_id`: stable filename-based identifier.
- `title`: Markdown H1.
- `access`: `engineer` or `manager`.
- `source_type`: catalog, runbook, incident or policy.
- `chunk_id`: stable chunk identifier derived from document ID and chunk ordinal.

All records are generated fictional examples. No real customer, company or production information is included.
