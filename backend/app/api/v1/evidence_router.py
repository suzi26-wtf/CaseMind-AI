from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.evidence_service import EvidenceService
from app.services.pipeline_service import PipelineService
from app.services.custody_service import ChainOfCustodyService
from app.schemas.evidence import EvidenceOut
from app.schemas.custody import CustodyLogOut, IntegrityVerificationResult
from app.api.deps import get_current_user_optional
from app.models.user import User

router = APIRouter(prefix="/evidence", tags=["Evidence & Chain of Custody"])


@router.post("/upload", response_model=EvidenceOut, status_code=status.HTTP_201_CREATED)
async def upload_evidence(
    case_id: str = Form(...),
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    description: str = Form(""),
    source_origin: str = Form("Digital Ingest"),
    run_ai_pipeline: bool = Form(True),
    user: Optional[User] = Depends(get_current_user_optional),
    session: AsyncSession = Depends(get_db),
):
    actor_name = user.full_name if user else "Lead Examiner"
    actor_id = user.id if user else None

    if run_ai_pipeline:
        pipeline = PipelineService(session)
        res = await pipeline.execute_full_pipeline(
            case_id=case_id,
            upload_file=file,
            title=title or "",
            description=description,
            source_origin=source_origin,
            actor_name=actor_name,
        )
        return res["evidence"]
    else:
        service = EvidenceService(session)
        return await service.ingest_file(
            case_id=case_id,
            upload_file=file,
            title=title,
            description=description,
            source_origin=source_origin,
            actor_name=actor_name,
            actor_id=actor_id,
        )


@router.get("/case/{case_id}", response_model=List[EvidenceOut])
async def list_case_evidence(case_id: str, session: AsyncSession = Depends(get_db)):
    service = EvidenceService(session)
    return await service.list_by_case(case_id)


@router.get("/{evidence_id}", response_model=EvidenceOut)
async def get_evidence(evidence_id: str, session: AsyncSession = Depends(get_db)):
    service = EvidenceService(session)
    return await service.get_evidence(evidence_id)


@router.get("/{evidence_id}/custody", response_model=List[CustodyLogOut])
async def get_custody_history(evidence_id: str, session: AsyncSession = Depends(get_db)):
    service = ChainOfCustodyService(session)
    return await service.get_evidence_custody_history(evidence_id)


@router.post("/{evidence_id}/verify-integrity", response_model=IntegrityVerificationResult)
async def verify_evidence_integrity(
    evidence_id: str,
    user: Optional[User] = Depends(get_current_user_optional),
    session: AsyncSession = Depends(get_db),
):
    """
    On-demand cryptographic SHA-256 integrity verification.
    Re-hashes physical file on disk, compares against original intake hash,
    and logs verification result in the immutable audit ledger.
    """
    service = ChainOfCustodyService(session)
    actor_name = user.full_name if user else "Cryptographic Auditor"
    actor_id = user.id if user else None
    return await service.verify_evidence_integrity(
        evidence_id=evidence_id,
        actor_name=actor_name,
        actor_id=actor_id,
    )


@router.delete("/{evidence_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_evidence(evidence_id: str, session: AsyncSession = Depends(get_db)):
    service = EvidenceService(session)
    await service.delete_evidence(evidence_id)
    return None
