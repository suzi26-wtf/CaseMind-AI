# CaseMind AI — System Architecture & Design Specification

## 1. Clean Architecture Paradigm

CaseMind AI is designed strictly according to Clean Architecture and Domain-Driven Design (DDD) principles. The system enforces unidirectional dependency boundaries:

```
[ HTTP Requests / SSE Streams ]
              │
              ▼
    [ API Routers (FastAPI) ]
              │
              ▼
   [ Pydantic v2 Schemas ]
              │
              ▼
    [ Domain Services Layer ] ◄───► [ AI Provider Registry ]
              │                               │
              ▼                               ▼
 [ SQLAlchemy Repositories ]          [ Google Gemini / Local Engine ]
              │
              ▼
 [ Database Engine (AsyncSession) ]
```

### Layer Rules
1. **API Routers (`app/api/v1`)**: Exclusively responsible for request deserialization, dependency injection, and HTTP status code mappings. Never contain business logic.
2. **Schemas (`app/schemas`)**: Pydantic v2 models that validate request payloads, enforce field constraints, and format outgoing DTOs.
3. **Services (`app/services`)**: Encapsulate all investigation business rules, cryptographic operations, computer vision calculations, NetworkX analytics, and AI reasoning pipelines.
4. **Repositories (`app/repositories`)**: Encapsulate database query execution using async SQLAlchemy `select` and `execute` statements.
5. **Providers (`app/providers`)**: Implement a unified protocol for LLM reasoning, isolating external vendor APIs (Google Gemini) behind clean interfaces.

---

## 2. Multi-Modal AI Forensic Pipeline

When an evidence file is ingested, the system executes an automated 5-stage pipeline:

```mermaid
sequenceDiagram
    autonumber
    actor Investigator
    participant API as FastAPI Router
    participant Pipe as PipelineService
    participant Custody as ChainOfCustodyService
    participant Vision as ForensicsService (ELA/EXIF)
    participant NER as EntityExtractionEngine
    participant Graph as KnowledgeGraphService
    participant Time as TimelineService

    Investigator->>API: Upload File (Image / PDF / Doc)
    API->>Pipe: execute_full_pipeline(case_id, file)
    Pipe->>Custody: calculate_sha256() & log INTAKE event
    Pipe->>Vision: run_forensic_analysis() (ELA, Noise, EXIF, PDF OCR)
    Pipe->>NER: extract_all_entities(text, metadata)
    Pipe->>Graph: add_entity() & add_relationship()
    Pipe->>Time: add_event() & detect_temporal_conflicts()
    Pipe-->>API: Return EvidenceOut + ForensicsReportOut
    API-->>Investigator: Instant Full Forensic Dossier
```

---

## 3. Cryptographic Chain of Custody Specification

To meet courtroom and legal admissibility standards, CaseMind AI implements an immutable provenance model:
- **Intake Hashing**: SHA-256 computed on raw byte stream before writing to disk.
- **HMAC Signatures**: Every custody event (`INTAKE`, `FORENSIC_SCAN`, `VERIFY`, `TRANSFER`, `EXPORT`) is cryptographically signed using an HMAC-SHA256 signature digest:
  $$\text{Signature} = \text{HMAC-SHA256}(K, \text{EvidenceID} \parallel \text{Action} \parallel \text{SHA256} \parallel \text{Timestamp})$$
- **On-Demand Re-hashing**: The backend reads the physical file from disk, recalculates SHA-256, and verifies equivalence against the initial intake record. Any byte modification immediately flips the status to `TAMPERED` and logs an alert.

---

## 4. Computer Vision Forensics Heuristics

### Error Level Analysis (ELA)
1. Ingest original JPEG image $I_0$.
2. Resave to in-memory buffer at quality $Q=90$, producing $I_{90}$.
3. Calculate absolute difference: $\Delta = |I_0 - I_{90}|$.
4. Multiply by brightness scaling factor $S = \min(255/\max(\Delta), 15)$.
5. Partition image into $4 \times 4$ spatial grid and measure error standard deviation across blocks. High block variance indicates localized digital tampering.

### High-Pass Noise Analysis
1. Convert image to grayscale $L$.
2. Apply $3 \times 3$ median filter to estimate the smooth low-frequency signal $L_{\text{smooth}}$.
3. Compute high-frequency noise residual: $N = |L - L_{\text{smooth}}|$.
4. Compare noise variance across quadrants to detect spliced insertions from foreign cameras.
