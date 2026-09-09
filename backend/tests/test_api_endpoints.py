import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "HEALTHY"
    assert data["service"] == "CaseMind AI"


@pytest.mark.asyncio
async def test_auth_login(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "agent@casemind.ai", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["email"] == "agent@casemind.ai"
    assert data["clearance_level"] == "TOP_SECRET"


@pytest.mark.asyncio
async def test_list_cases(client: AsyncClient):
    response = await client.get("/api/v1/cases")
    assert response.status_code == 200
    cases = response.json()
    assert len(cases) >= 1
    assert any(c["case_number"] == "CASE-2026-CYBERLOOM" for c in cases)


@pytest.mark.asyncio
async def test_case_details_and_evidence(client: AsyncClient):
    cases_res = await client.get("/api/v1/cases")
    case = cases_res.json()[0]
    case_id = case["id"]

    # Get single case
    case_res = await client.get(f"/api/v1/cases/{case_id}")
    assert case_res.status_code == 200
    assert case_res.json()["id"] == case_id

    # Get evidence list
    ev_res = await client.get(f"/api/v1/evidence/case/{case_id}")
    assert ev_res.status_code == 200
    evidence_list = ev_res.json()
    assert len(evidence_list) >= 1
    
    first_ev = evidence_list[0]
    assert "sha256_hash" in first_ev
    assert first_ev["integrity_status"] == "VERIFIED"


@pytest.mark.asyncio
async def test_chain_of_custody_and_integrity_verification(client: AsyncClient):
    # Retrieve evidence item
    cases_res = await client.get("/api/v1/cases")
    case_id = cases_res.json()[0]["id"]
    ev_res = await client.get(f"/api/v1/evidence/case/{case_id}")
    first_ev = ev_res.json()[0]
    ev_id = first_ev["id"]

    # Check custody history
    custody_res = await client.get(f"/api/v1/evidence/{ev_id}/custody")
    assert custody_res.status_code == 200
    custody_logs = custody_res.json()
    assert len(custody_logs) >= 1
    assert any(log["action"] == "INTAKE" for log in custody_logs)

    # Trigger On-Demand Integrity Verification (Rehash)
    verify_res = await client.post(f"/api/v1/evidence/{ev_id}/verify-integrity")
    assert verify_res.status_code == 200
    v_data = verify_res.json()
    assert v_data["is_valid"] is True
    assert v_data["status"] == "VERIFIED"
    assert v_data["original_sha256"] == v_data["computed_sha256"]


@pytest.mark.asyncio
async def test_knowledge_graph_endpoint(client: AsyncClient):
    cases_res = await client.get("/api/v1/cases")
    case_id = cases_res.json()[0]["id"]

    graph_res = await client.get(f"/api/v1/graph/{case_id}")
    assert graph_res.status_code == 200
    graph_data = graph_res.json()
    assert graph_data["total_nodes"] >= 2
    assert graph_data["total_edges"] >= 1
    assert len(graph_data["key_suspects"]) >= 1


@pytest.mark.asyncio
async def test_timeline_endpoint(client: AsyncClient):
    cases_res = await client.get("/api/v1/cases")
    case_id = cases_res.json()[0]["id"]

    tl_res = await client.get(f"/api/v1/timeline/{case_id}")
    assert tl_res.status_code == 200
    tl_data = tl_res.json()
    assert tl_data["total_events"] >= 2
    assert tl_data["conflict_count"] >= 1


@pytest.mark.asyncio
async def test_forensics_report_endpoint(client: AsyncClient):
    cases_res = await client.get("/api/v1/cases")
    case_id = cases_res.json()[0]["id"]
    ev_res = await client.get(f"/api/v1/evidence/case/{case_id}")
    ev_id = ev_res.json()[0]["id"]

    f_res = await client.get(f"/api/v1/forensics/{ev_id}")
    assert f_res.status_code == 200
    f_data = f_res.json()
    assert "overall_tampering_verdict" in f_data
    assert "forensic_confidence" in f_data
    assert "evidence_coverage" in f_data
    assert "forensic_assessment" in f_data
    assert f_data["evidence_coverage"]["coverage_percentage"] >= 50
    assert "mandatory_disclaimer" in f_data["forensic_assessment"]


@pytest.mark.asyncio
async def test_investigation_notes(client: AsyncClient):
    cases_res = await client.get("/api/v1/cases")
    case_id = cases_res.json()[0]["id"]

    # Create note
    create_res = await client.post(
        "/api/v1/notes",
        json={
            "case_id": case_id,
            "title": "Hypothesis: Secondary Escrow Breach",
            "content": "Observed localized ELA anomaly on Exhibit 1 corroborates discrepancy.",
            "tags": ["HYPOTHESIS", "ELA"],
            "source_type": "MANUAL_INVESTIGATOR",
            "is_pinned": True,
            "linked_algorithms": ["ELA"],
        },
    )
    assert create_res.status_code == 200
    created_note = create_res.json()
    assert created_note["title"] == "Hypothesis: Secondary Escrow Breach"
    assert created_note["is_pinned"] is True
    note_id = created_note["id"]

    # List notes
    list_res = await client.get(f"/api/v1/notes/case/{case_id}")
    assert list_res.status_code == 200
    notes = list_res.json()
    assert len(notes) >= 1
    assert any(n["id"] == note_id for n in notes)

    # Delete note
    del_res = await client.delete(f"/api/v1/notes/{note_id}")
    assert del_res.status_code == 200
    assert del_res.json()["deleted"] is True


@pytest.mark.asyncio
async def test_chat_and_explainability(client: AsyncClient):
    cases_res = await client.get("/api/v1/cases")
    case_id = cases_res.json()[0]["id"]

    # Send chat query
    chat_res = await client.post(
        "/api/v1/chat",
        json={"case_id": case_id, "message": "Verify chain of custody on all wire receipts."},
    )
    assert chat_res.status_code == 200
    chat_data = chat_res.json()
    assert "content" in chat_data
    assert len(chat_data["reasoning_steps"]) >= 1
    assert "id" in chat_data

    # Check explainability telemetry
    msg_id = chat_data["id"]
    exp_res = await client.get(f"/api/v1/explainability/{msg_id}")
    assert exp_res.status_code == 200
    exp_data = exp_res.json()
    assert exp_data["message_id"] == msg_id
    assert exp_data["overall_confidence"] > 0.5
    assert len(exp_data["confidence_breakdown"]) >= 1


@pytest.mark.asyncio
async def test_generate_pdf_report(client: AsyncClient):
    cases_res = await client.get("/api/v1/cases")
    case_id = cases_res.json()[0]["id"]

    rep_res = await client.post(
        "/api/v1/reports/generate",
        json={
            "case_id": case_id,
            "title": "Executive Forensic Dossier Test",
            "report_type": "EXECUTIVE_DOSSIER",
            "format": "PDF",
        },
    )
    assert rep_res.status_code == 201
    rep_data = rep_res.json()
    assert rep_data["format"] == "PDF"
    assert rep_data["download_url"] is not None
