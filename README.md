# CaseMind AI 🛡️
> **AI-Powered Digital Investigation & Multimedia Forensics Workspace**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111%2B-009688.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB.svg)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6.svg)](https://www.typescriptlang.org)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4-38B2AC.svg)](https://tailwindcss.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://docker.com)
[![CI](https://img.shields.io/badge/Build-Passing-brightgreen.svg)]()

CaseMind AI is a commercial-grade digital investigation and forensic intelligence platform built for complex enterprise, financial crime, and defense-grade investigative workflows. It pairs advanced computer vision heuristics (Error Level Analysis, high-pass noise variance, deep EXIF GPS parsing) with PDF intelligence, an interactive NetworkX knowledge graph, a dynamic temporal conflict timeline, an explainable Gemini-powered copilot, an automated **Cryptographic Chain of Custody**, and a ReportLab Executive PDF generator.

---

## 🌟 Key Capabilities

### 1. Cryptographic Chain of Custody & Audit Trail 🔥
- **Automatic Intake Hashing:** Every ingested digital asset is instantly hashed via **SHA-256** upon intake.
- **On-Demand Integrity Verification:** 1-click cryptographic re-hashing against the original physical file on disk to guarantee zero post-ingest tampering.
- **HMAC Provable Audit Ledger:** Every evidence transfer, forensic scan, and export event is cryptographically signed and permanently logged in the custody ledger.

### 2. Image Forensics Studio
- **Error Level Analysis (ELA):** Detects localized JPEG compression discrepancies and spliced text/stamps at adjustable 15x resave amplification.
- **High-Pass Noise Variance:** Maps sensor noise distributions across image quadrants to expose composite splicing.
- **Deep EXIF & GPS Parser:** Extracts camera make, model, lens parameters, software signatures (*Adobe Photoshop, Midjourney, Canva*), and resolves exact GPS map coordinates.

### 3. Document & PDF Intelligence
- **PyMuPDF Extraction:** Parses complex legal agreements, contracts, and financial statements.
- **Clause Risk Classifier:** Categorizes clauses into Financial Settlement, Executive Power of Attorney, Sanctions Compliance, and Confidentiality.
- **Contradiction Matrix:** Detects cross-document monetary discrepancies (e.g. `$14.85M` vs `$24.5M`) and conflicting dates.

### 4. Knowledge Graph (NetworkX + React Flow)
- **Interactive Graph Canvas:** Custom dark-glass nodes for Suspects, Shell Companies, Financial Accounts, and Locations.
- **Network Centrality Engine:** Calculates Betweenness and Degree Centrality to identify key ringleaders and money conduits.

### 5. Dynamic Timeline & Conflict Matrix
- **Chronological Event Stream:** Sequenced from document dates, EXIF hardware timestamps, and transaction ledgers.
- **Temporal Impossibility Detector:** Flags impossible travel between distant geographic locations (e.g. Zurich vs New York).

### 6. Explainable AI Copilot (Google Gemini + Local Engine)
- **Multi-Modal Reasoning:** Multi-step deduction citing specific Evidence IDs (`EVD-2026-001`).
- **Telemetry & Explainability Modal:** Inspect exact prompt payloads, token counts, inference latencies (ms), confidence factor weights, and alternative hypotheses.
- **Zero-Config Out-of-the-Box Mode:** Automatically uses the intelligent local forensic engine when no Gemini API key is configured.

### 7. Executive Report Studio (ReportLab PDF)
- **Certified PDF Dossiers:** High-impact executive reports complete with case metadata, security clearance badges, evidence tables, timeline chronologies, entity matrices, and legal certification blocks.
- **Multi-Format Export:** PDF, Markdown, HTML, and JSON dossier formats.

---

## 🏗️ Architecture

```
CaseMind-AI/
├── backend/
│   ├── app/
│   │   ├── api/v1/         # REST API Routers (/auth, /cases, /evidence, /forensics, /graph, /timeline, /chat, /reports)
│   │   ├── core/           # Security, async database engine, config, logging, exceptions
│   │   ├── models/         # SQLAlchemy 2.0 async declarative models (Case, Evidence, CustodyLog, etc.)
│   │   ├── schemas/        # Pydantic v2 schemas with strict validation
│   │   ├── repositories/   # Async Repository Pattern for database operations
│   │   ├── providers/      # AI Provider Registry (Google Gemini + Local Forensic Reasoner)
│   │   ├── forensics/      # Computer vision (ELA, Noise, EXIF), PDF processor, NER extractor
│   │   └── services/       # Domain services (Case, Custody, Evidence, Forensics, Graph, Timeline, Chat, Reports)
│   └── tests/              # 100% Passing Pytest test suite
├── frontend/
│   ├── src/
│   │   ├── components/     # Studios (Custody, ImageForensics, DocumentForensics, Graph, Timeline, Chat, Reports)
│   │   ├── services/       # REST API client
│   │   ├── types/          # TypeScript definitions matching backend
│   │   └── App.tsx         # Responsive dark obsidian investigation workspace
└── docker-compose.yml      # Single-command fullstack deployment
```

---

## 🚀 Quickstart Guide

### Prerequisites
- Python 3.12+
- Node.js 18+ and npm

### 1. Backend Setup
```bash
cd backend
python -m venv .venv

# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
The backend will automatically create tables and pre-populate the showcase investigation (*"Operation CyberLoom"*).
API Documentation is available at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser to launch the CaseMind AI workspace.

### 3. Docker Deployment
```bash
docker-compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/docs`

---

## 🧪 Testing & Verification

Run the comprehensive pytest test suite:
```bash
cd backend
pytest -v
```

Test the production frontend build:
```bash
cd frontend
npm run build
```

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
