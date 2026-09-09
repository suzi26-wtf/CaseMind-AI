# CaseMind AI — Database Architecture & Schema Specification

CaseMind AI uses **SQLAlchemy 2.0 Async** with full compatibility for **SQLite** (development/local) and **PostgreSQL** (production).

---

## 1. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o{ CASES : manages
    CASES ||--o{ EVIDENCE : contains
    CASES ||--o{ ENTITIES : extracts
    CASES ||--o{ RELATIONSHIPS : connects
    CASES ||--o{ TIMELINE_EVENTS : sequences
    CASES ||--o{ CHAT_MESSAGES : logs
    CASES ||--o{ REPORTS : generates

    EVIDENCE ||--o{ CUSTODY_LOGS : records
    EVIDENCE ||--o{ FORENSIC_ARTIFACTS : produces
    EVIDENCE ||--o{ TIMELINE_EVENTS : references

    ENTITIES ||--o{ RELATIONSHIPS : source_of
    ENTITIES ||--o{ RELATIONSHIPS : target_of

    USERS {
        string id PK
        string email UK
        string full_name
        string role
        string clearance_level
        string badge_number
        boolean is_active
        datetime created_at
    }

    CASES {
        string id PK
        string case_number UK
        string title
        text description
        string status
        string priority
        string security_clearance
        string lead_investigator_id FK
        json tags
        datetime incident_date
        text summary_ai
        datetime created_at
    }

    EVIDENCE {
        string id PK
        string case_id FK
        string evidence_number
        string title
        string original_filename
        string stored_filename
        string file_type
        string mime_type
        int file_size_bytes
        string sha256_hash
        string source_origin
        string status
        string integrity_status
        datetime last_verified_at
        json metadata_extracted
        datetime created_at
    }

    CUSTODY_LOGS {
        string id PK
        string evidence_id FK
        string action
        string actor_name
        datetime timestamp
        string recorded_sha256
        text notes
        string signature_digest
    }

    FORENSIC_ARTIFACTS {
        string id PK
        string evidence_id FK
        string artifact_type
        string artifact_path
        float confidence_score
        boolean anomaly_detected
        string verdict_summary
        json data_payload
        datetime created_at
    }

    ENTITIES {
        string id PK
        string case_id FK
        string name
        string entity_type
        string category
        text role_description
        float confidence_score
        int mentions_count
        json source_evidence_ids
        json metadata_payload
        datetime created_at
    }

    RELATIONSHIPS {
        string id PK
        string case_id FK
        string source_entity_id FK
        string target_entity_id FK
        string relation_type
        text description
        float weight
        float confidence_score
        json source_evidence_ids
        datetime created_at
    }

    TIMELINE_EVENTS {
        string id PK
        string case_id FK
        string evidence_id FK
        datetime event_timestamp
        string title
        text description
        string category
        string location
        json actor_names
        float confidence_score
        boolean is_conflicting
        text conflict_details
        datetime created_at
    }

    CHAT_MESSAGES {
        string id PK
        string case_id FK
        string sender
        text content
        json reasoning_steps
        json cited_evidence_ids
        float confidence_score
        json alternative_hypotheses
        text prompt_used
        string model_name
        int token_count
        int latency_ms
        datetime created_at
    }

    REPORTS {
        string id PK
        string case_id FK
        string title
        string report_type
        string format
        string file_path
        text content
        string generated_by
        boolean is_final
        datetime created_at
    }
```

---

## 2. Indexing Strategy

- `cases.case_number`: Unique B-tree index for rapid case lookup.
- `evidence.case_id` & `evidence.sha256_hash`: Compound lookup for cryptographic hash checking.
- `custody_logs.evidence_id` & `custody_logs.timestamp`: Ordered indexing for chronological audit reconstruction.
- `entities.case_id` & `entities.name`: Case-scoped entity resolution.
- `timeline_events.case_id` & `timeline_events.event_timestamp`: Fast time-window filtering.
