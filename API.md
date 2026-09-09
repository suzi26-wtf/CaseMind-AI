# CaseMind AI — REST API Specification

The CaseMind AI API is versioned under `/api/v1` and fully documented via OpenAPI / Swagger UI at `/docs`.

---

## 1. Authentication (`/api/v1/auth`)

### `POST /api/v1/auth/login`
Authenticates an investigator and returns a signed JWT access token.
```json
// Request
{
  "email": "agent@casemind.ai",
  "password": "password123"
}

// Response (200 OK)
{
  "access_token": "eyJhbGciOiJIUzI1NiIsIn...",
  "token_type": "bearer",
  "user_id": "usr_991823",
  "email": "agent@casemind.ai",
  "full_name": "Special Agent Sarah Vance",
  "role": "investigator",
  "clearance_level": "TOP_SECRET"
}
```

---

## 2. Case Workspaces (`/api/v1/cases`)

### `GET /api/v1/cases`
Lists investigation cases with evidence, entity, and timeline counts.

### `POST /api/v1/cases`
Creates a new investigative case.
```json
// Request
{
  "title": "Operation CyberLoom: Financial Fraud",
  "description": "Cross-border investigation into structured laundering.",
  "priority": "CRITICAL",
  "security_clearance": "TOP_SECRET",
  "tags": ["Fraud", "Offshore"]
}
```

---

## 3. Evidence & Chain of Custody (`/api/v1/evidence`)

### `POST /api/v1/evidence/upload`
Uploads a file, hashes via SHA-256, seals custody log, and executes automated AI pipeline.
- `multipart/form-data`: `case_id`, `file`, `title`, `description`, `source_origin`, `run_ai_pipeline`

### `POST /api/v1/evidence/{id}/verify-integrity` 🔥
Recomputes the file's SHA-256 hash on disk and compares against intake record.
```json
// Response (200 OK)
{
  "evidence_id": "evd_109283",
  "original_sha256": "c48f219087ea3819...",
  "computed_sha256": "c48f219087ea3819...",
  "is_valid": true,
  "status": "VERIFIED",
  "verified_at": "2026-10-10T08:00:00Z",
  "message": "Integrity check passed. SHA-256 match confirmed."
}
```

### `GET /api/v1/evidence/{id}/custody`
Returns the immutable provenance history of all custody events for an asset.

---

## 4. Forensic Suite (`/api/v1/forensics`)

### `GET /api/v1/forensics/{evidence_id}`
Returns deep forensic data including Error Level Analysis (ELA), High-Pass Noise variance, EXIF GPS coordinates, and PDF contradiction analysis.

---

## 5. Knowledge Graph (`/api/v1/graph`)

### `GET /api/v1/graph/{case_id}`
Returns React Flow nodes and edges with NetworkX Betweenness Centrality weights.

---

## 6. Dynamic Timeline (`/api/v1/timeline`)

### `GET /api/v1/timeline/{case_id}`
Returns chronological timeline events and flagged temporal travel conflicts.

---

## 7. AI Copilot & Telemetry (`/api/v1/chat` & `/api/v1/explainability`)

### `POST /api/v1/chat`
Dispatches reasoning query to active AI Provider.

### `GET /api/v1/explainability/{message_id}`
Returns token counts, inference latency, exact prompt payload, and confidence calibration weights.

---

## 8. Reports Studio (`/api/v1/reports`)

### `POST /api/v1/reports/generate`
Compiles an Executive PDF dossier using ReportLab or exports Markdown/JSON.
