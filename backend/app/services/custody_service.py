import hashlib
import hmac
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.evidence import Evidence
from app.models.custody_log import CustodyLog
from app.repositories.evidence_repository import EvidenceRepository
from app.repositories.custody_repository import CustodyRepository
from app.schemas.custody import CustodyLogOut, IntegrityVerificationResult
from app.core.exceptions import NotFoundException
from app.core.config import settings
from app.core.logging import logger


class ChainOfCustodyService:
    """
    Forensic Chain of Custody & Cryptographic Audit Trail Service.
    Enforces immutable provenance, ingest hashing, and on-demand integrity verification.
    """

    def __init__(self, session: AsyncSession):
        self.session = session
        self.evidence_repo = EvidenceRepository(session)
        self.custody_repo = CustodyRepository(session)

    @staticmethod
    def calculate_sha256(file_path: str) -> str:
        """Calculates cryptographic SHA-256 checksum of a file on disk."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File for hashing not found: {file_path}")

        sha256 = hashlib.sha256()
        with open(path, "rb") as f:
            while chunk := f.read(65536):
                sha256.update(chunk)
        return sha256.hexdigest()

    @staticmethod
    def generate_custody_signature(evidence_id: str, action: str, recorded_sha256: str, timestamp_str: str) -> str:
        """Generates an HMAC digital signature seal for the custody event."""
        payload = f"{evidence_id}|{action}|{recorded_sha256}|{timestamp_str}".encode("utf-8")
        return hmac.new(settings.SECRET_KEY.encode("utf-8"), payload, hashlib.sha256).hexdigest()

    async def log_custody_event(
        self,
        evidence_id: str,
        action: str,
        actor_name: str,
        actor_id: Optional[str] = None,
        notes: str = "",
        recorded_sha256: Optional[str] = None,
    ) -> CustodyLogOut:
        evidence = await self.evidence_repo.get(evidence_id)
        if not evidence:
            raise NotFoundException("Evidence", evidence_id)

        sha = recorded_sha256 or evidence.sha256_hash
        now = datetime.now(timezone.utc)
        sig = self.generate_custody_signature(evidence_id, action, sha, now.isoformat())

        log_entry = CustodyLog(
            evidence_id=evidence_id,
            action=action,
            actor_id=actor_id,
            actor_name=actor_name,
            timestamp=now,
            recorded_sha256=sha,
            notes=notes,
            signature_digest=sig,
        )

        saved = await self.custody_repo.create(log_entry)
        logger.info(f"Chain of Custody Event Logged: [{action}] for Evidence {evidence_id} by {actor_name}")
        return CustodyLogOut.model_validate(saved)

    async def verify_evidence_integrity(
        self,
        evidence_id: str,
        actor_name: str = "Forensic Validator",
        actor_id: Optional[str] = None,
    ) -> IntegrityVerificationResult:
        """
        Recomputes SHA-256 hash of physical file and compares against initial ingest hash.
        Logs an immutable verification record in the custody ledger.
        """
        evidence = await self.evidence_repo.get(evidence_id)
        if not evidence:
            raise NotFoundException("Evidence", evidence_id)

        original_sha = evidence.sha256_hash
        now = datetime.now(timezone.utc)

        try:
            computed_sha = self.calculate_sha256(evidence.file_path)
        except Exception as e:
            computed_sha = "ERROR_FILE_UNREADABLE"
            logger.error(f"Integrity check failed: {e}")

        is_valid = (original_sha.lower() == computed_sha.lower())
        status_label = "VERIFIED" if is_valid else "TAMPERED"

        evidence.integrity_status = status_label
        evidence.last_verified_at = now
        await self.evidence_repo.update(evidence)

        # Record in custody ledger
        action = "VERIFICATION_SUCCESS" if is_valid else "VERIFICATION_FAILURE"
        notes = (
            f"Integrity check passed. SHA-256 match confirmed: {computed_sha[:16]}..."
            if is_valid
            else f"CRITICAL INTEGRITY BREACH: Expected {original_sha}, found {computed_sha}"
        )

        await self.log_custody_event(
            evidence_id=evidence.id,
            action=action,
            actor_name=actor_name,
            actor_id=actor_id,
            notes=notes,
            recorded_sha256=computed_sha,
        )

        return IntegrityVerificationResult(
            evidence_id=evidence.id,
            original_sha256=original_sha,
            computed_sha256=computed_sha,
            is_valid=is_valid,
            status=status_label,
            verified_at=now,
            message=notes,
        )

    async def get_evidence_custody_history(self, evidence_id: str) -> List[CustodyLogOut]:
        logs = await self.custody_repo.list_by_evidence(evidence_id)
        return [CustodyLogOut.model_validate(log) for log in logs]
