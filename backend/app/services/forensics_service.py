from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.evidence import Evidence
from app.models.forensic_artifact import ForensicArtifact
from app.repositories.evidence_repository import EvidenceRepository
from app.repositories.forensic_artifact_repository import ForensicArtifactRepository
from app.services.custody_service import ChainOfCustodyService
from app.forensics.image_ela import generate_error_level_analysis
from app.forensics.image_noise import analyze_image_noise
from app.forensics.exif_inspector import extract_deep_exif
from app.forensics.clone_detector import detect_cloned_regions
from app.forensics.pdf_processor import process_pdf_document
from app.schemas.forensics import (
    ExifMetadata,
    ExifGps,
    ElaAnalysis,
    NoiseAnalysis,
    CloneAnalysis,
    DocumentAnalysis,
    DocumentClause,
    DocumentContradiction,
    EvidenceCoverage,
    EvidenceSourceStatus,
    ConfidenceContributors,
    ObservedCharacteristic,
    ForensicAssessment,
    ForensicsReportOut,
)
from app.core.exceptions import NotFoundException, ForensicsProcessingException
from app.core.logging import logger


class ForensicsService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.evidence_repo = EvidenceRepository(session)
        self.artifact_repo = ForensicArtifactRepository(session)
        self.custody_service = ChainOfCustodyService(session)

    async def run_forensic_analysis(
        self,
        evidence_id: str,
        actor_name: str = "Forensics Engine",
    ) -> ForensicsReportOut:
        evidence = await self.evidence_repo.get(evidence_id)
        if not evidence:
            raise NotFoundException("Evidence", evidence_id)

        file_path = evidence.file_path
        if not Path(file_path).exists():
            raise ForensicsProcessingException("file_access", f"File {file_path} not found on disk.")

        exif_out: Optional[ExifMetadata] = None
        ela_out: Optional[ElaAnalysis] = None
        noise_out: Optional[NoiseAnalysis] = None
        clone_out: Optional[CloneAnalysis] = None
        doc_out: Optional[DocumentAnalysis] = None

        evidence_sources: List[EvidenceSourceStatus] = []
        observed_characteristics: List[ObservedCharacteristic] = []
        assessment_notes: List[str] = []
        tamper_flags: List[str] = []

        # Vector 1: Cryptographic Chain of Custody
        custody_status = "COMPLETED" if evidence.integrity_status == "VERIFIED" else "ANOMALY"
        evidence_sources.append(
            EvidenceSourceStatus(
                name="Chain of Custody",
                status=custody_status,
                summary=f"SHA-256 seal: {evidence.sha256_hash[:16]}... ({evidence.integrity_status})",
                icon_type="custody",
            )
        )

        if evidence.file_type == "IMAGE":
            # 1. EXIF Metadata
            try:
                exif_data = extract_deep_exif(file_path)
                has_exif = exif_data.get("has_exif", False)
                gps_data = exif_data.get("gps", {})
                gps_obj = ExifGps(
                    latitude=gps_data.get("latitude"),
                    longitude=gps_data.get("longitude"),
                    altitude=gps_data.get("altitude"),
                    address_resolved=gps_data.get("address_resolved"),
                    status=gps_data.get("status", "Not Present / No Geotagging"),
                )

                exif_out = ExifMetadata(
                    has_exif=has_exif,
                    missing_reasons=exif_data.get("missing_reasons", []),
                    camera_make=exif_data.get("camera_make"),
                    camera_model=exif_data.get("camera_model"),
                    lens_model=exif_data.get("lens_model"),
                    software=exif_data.get("software"),
                    iso=exif_data.get("iso"),
                    focal_length=exif_data.get("focal_length"),
                    exposure_time=exif_data.get("exposure_time"),
                    f_number=exif_data.get("f_number"),
                    gps=gps_obj,
                    raw_tags=exif_data.get("raw_tags", {}),
                    editing_software_detected=exif_data.get("editing_software_detected", False),
                    possible_software_signature=exif_data.get("possible_software_signature"),
                )

                if has_exif:
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="EXIF Metadata",
                            status="COMPLETED",
                            summary=f"{exif_out.camera_make or 'Camera'} {exif_out.camera_model or ''} parsed successfully",
                            icon_type="exif",
                        )
                    )
                    observed_characteristics.append(
                        ObservedCharacteristic(
                            indicator="Hardware EXIF Profile",
                            status="PRESENT",
                            interpretation=f"Embedded camera metadata matches {exif_out.camera_make} {exif_out.camera_model}",
                        )
                    )
                else:
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="EXIF Metadata",
                            status="MISSING",
                            summary="No EXIF headers found (stripped or screenshot)",
                            icon_type="exif",
                        )
                    )
                    observed_characteristics.append(
                        ObservedCharacteristic(
                            indicator="Metadata Header Availability",
                            status="ABSENT",
                            interpretation="EXIF metadata stripped (typical of WhatsApp/Instagram, screenshot, or Save for Web)",
                        )
                    )
                    assessment_notes.append("EXIF metadata is absent, preventing physical camera sensor origin verification.")

                if exif_out.editing_software_detected:
                    tamper_flags.append(f"Editing software signature detected: {exif_out.possible_software_signature}")
                    assessment_notes.append(f"Software metadata contains editing artifact ({exif_out.possible_software_signature}).")

            except Exception as e:
                logger.warning(f"EXIF parsing error: {e}")

            # 2. Error Level Analysis (ELA)
            try:
                ela_data = generate_error_level_analysis(file_path)
                ela_url = f"/storage/ela/{ela_data['ela_filename']}"
                ela_out = ElaAnalysis(
                    ela_image_url=ela_url,
                    resave_quality=ela_data["resave_quality"],
                    difference_scale=ela_data["difference_scale"],
                    mean_error=ela_data["mean_error"],
                    max_error=ela_data["max_error"],
                    std_error=ela_data.get("std_error", 0.0),
                    block_variance=ela_data.get("block_variance", 0.0),
                    detected_regions_count=ela_data.get("detected_regions_count", 0),
                    anomaly_detected=ela_data["anomaly_detected"],
                    tamper_probability=ela_data["tamper_probability"],
                    verdict=ela_data["verdict"],
                    disclaimer=ela_data.get("disclaimer", "No obvious JPEG recompression inconsistencies detected."),
                    details=f"Block variance: {ela_data.get('block_variance', 0.0)}",
                )

                if ela_out.anomaly_detected:
                    tamper_flags.append("High compression error variance in localized regions")
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="Error Level Analysis",
                            status="ANOMALY",
                            summary=f"Max Error: {ela_out.max_error} (elevated discrepancy in {ela_out.detected_regions_count} sectors)",
                            icon_type="ela",
                        )
                    )
                    observed_characteristics.append(
                        ObservedCharacteristic(
                            indicator="JPEG Quantization Error Consistency",
                            status="PRESENT",
                            interpretation=f"Localized error discrepancy (Max: {ela_out.max_error}, Variance: {ela_out.block_variance})",
                        )
                    )
                else:
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="Error Level Analysis",
                            status="COMPLETED",
                            summary=f"Max Error: {ela_out.max_error}, Avg: {ela_out.mean_error} (uniform error distribution)",
                            icon_type="ela",
                        )
                    )
                    observed_characteristics.append(
                        ObservedCharacteristic(
                            indicator="JPEG Quantization Error Consistency",
                            status="ABSENT",
                            interpretation="Uniform compression error distribution across the entire frame",
                        )
                    )

            except Exception as e:
                logger.warning(f"ELA processing error: {e}")

            # 3. High-Pass Sensor Noise Analysis
            try:
                noise_data = analyze_image_noise(file_path)
                noise_url = f"/storage/noise/{noise_data['noise_filename']}"
                noise_out = NoiseAnalysis(
                    noise_map_url=noise_url,
                    variance_score=noise_data["variance_score"],
                    quadrant_variance_ratio=noise_data["quadrant_variance_ratio"],
                    high_pass_residual=noise_data["high_pass_residual"],
                    is_spliced=noise_data["is_spliced"],
                    splice_confidence=noise_data["splice_confidence"],
                    verdict=noise_data["verdict"],
                )

                if noise_out.is_spliced:
                    tamper_flags.append("Noise variance asymmetry across image quadrants")
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="Sensor Noise",
                            status="ANOMALY",
                            summary=f"Quadrant variance ratio {noise_out.quadrant_variance_ratio}x indicates sensor noise asymmetry",
                            icon_type="noise",
                        )
                    )
                else:
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="Sensor Noise",
                            status="COMPLETED",
                            summary=f"Uniform high-frequency residual ({noise_out.high_pass_residual}) across quadrants",
                            icon_type="noise",
                        )
                    )
                    observed_characteristics.append(
                        ObservedCharacteristic(
                            indicator="High-Frequency Sensor Noise Residual",
                            status="PRESENT",
                            interpretation="Consistent spatial noise pattern across all image quadrants",
                        )
                    )

            except Exception as e:
                logger.warning(f"Noise analysis error: {e}")

            # 4. Copy-Move / Clone Keypoint Detection
            try:
                clone_data = detect_cloned_regions(file_path)
                clone_url = f"/storage/clone/{clone_data['clone_filename']}"
                clone_out = CloneAnalysis(
                    clone_map_url=clone_url,
                    keypoints_evaluated=clone_data["keypoints_evaluated"],
                    matched_clusters_count=clone_data["matched_clusters_count"],
                    clone_detected=clone_data["clone_detected"],
                    confidence_score=clone_data["confidence_score"],
                    verdict=clone_data["verdict"],
                )

                if clone_out.clone_detected:
                    tamper_flags.append(f"Clone stamp / copy-move duplication clusters ({clone_out.matched_clusters_count} matches)")
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="Clone Detection",
                            status="ANOMALY",
                            summary=f"Detected {clone_out.matched_clusters_count} correlated duplicated block clusters",
                            icon_type="clone",
                        )
                    )
                else:
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="Clone Detection",
                            status="COMPLETED",
                            summary=f"{clone_out.keypoints_evaluated} block tiles evaluated; no duplication clusters",
                            icon_type="clone",
                        )
                    )
                    observed_characteristics.append(
                        ObservedCharacteristic(
                            indicator="Copy-Move Region Duplication",
                            status="ABSENT",
                            interpretation="No correlated duplicate tile clusters found across the image canvas",
                        )
                    )

            except Exception as e:
                logger.warning(f"Clone detection error: {e}")

            # Vector 5: Reverse Image Search / Source Verification
            evidence_sources.append(
                EvidenceSourceStatus(
                    name="Reverse Image Search",
                    status="INCONCLUSIVE",
                    summary="External web crawler indexing not active in offline forensic sandbox",
                    icon_type="search",
                )
            )

        elif evidence.file_type in ["PDF", "DOCUMENT", "TEXT"]:
            # PDF / Document Processing
            try:
                if evidence.file_type == "PDF":
                    doc_data = process_pdf_document(file_path)
                else:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        text_content = f.read()
                    doc_data = {
                        "page_count": 1,
                        "word_count": len(text_content.split()),
                        "metadata": {"title": evidence.title},
                        "extracted_text_preview": text_content[:1200],
                        "full_text": text_content,
                        "clauses": [],
                        "contradictions": [],
                        "key_entities_found": [],
                        "language_detected": "en",
                    }

                clauses = [
                    DocumentClause(
                        clause_number=c["clause_number"],
                        title=c["title"],
                        text_snippet=c["text_snippet"],
                        risk_level=c["risk_level"],
                        category=c["category"],
                        tags=c.get("tags", []),
                    )
                    for c in doc_data.get("clauses", [])
                ]

                contradictions = [
                    DocumentContradiction(
                        statement_a=cnt["statement_a"],
                        statement_b=cnt["statement_b"],
                        source_a=cnt["source_a"],
                        source_b=cnt["source_b"],
                        severity=cnt["severity"],
                        explanation=cnt["explanation"],
                    )
                    for cnt in doc_data.get("contradictions", [])
                ]

                doc_out = DocumentAnalysis(
                    page_count=doc_data["page_count"],
                    word_count=doc_data["word_count"],
                    extracted_text_preview=doc_data["extracted_text_preview"],
                    clauses=clauses,
                    contradictions=contradictions,
                    key_entities_found=doc_data["key_entities_found"],
                    language_detected=doc_data["language_detected"],
                )

                evidence_sources.append(
                    EvidenceSourceStatus(
                        name="Document OCR / Text Extraction",
                        status="COMPLETED",
                        summary=f"Parsed {doc_out.page_count} pages, {len(clauses)} clauses, {doc_out.word_count} words",
                        icon_type="ocr",
                    )
                )

                if contradictions:
                    tamper_flags.append(f"Detected {len(contradictions)} cross-document monetary / temporal contradiction(s)")
                    evidence_sources.append(
                        EvidenceSourceStatus(
                            name="Contradiction Matrix",
                            status="ANOMALY",
                            summary=f"{len(contradictions)} conflicting clauses identified between related exhibits",
                            icon_type="contradiction",
                        )
                    )

            except Exception as e:
                logger.warning(f"Document processing error: {e}")

        # Compute Evidence Coverage & Assessment Metrics
        total_vectors = 7 if evidence.file_type == "IMAGE" else 4
        completed_vectors = len([s for s in evidence_sources if s.status in ["COMPLETED", "ANOMALY"]])
        coverage_pct = min(100, int((completed_vectors / total_vectors) * 100))

        # Determine Evidence Quality & Assessment Confidence
        has_exif_data = bool(exif_out and exif_out.has_exif)
        quality_of_evidence = "High" if (has_exif_data and coverage_pct >= 80) else ("Medium" if coverage_pct >= 60 else "Low")
        
        if len(tamper_flags) >= 2:
            assessment_status = "Manipulation indicators detected"
            overall_verdict = "LIKELY_ALTERED"
            assessment_confidence = "High"
            assessment_notes.append("Multiple corroborating forensic anomalies detected across independent analytical vectors.")
        elif len(tamper_flags) == 1:
            assessment_status = "Inconclusive / Isolated anomaly"
            overall_verdict = "SUSPICIOUS"
            assessment_confidence = "Medium"
            assessment_notes.append("Single isolated discrepancy observed; secondary verification recommended.")
        else:
            assessment_status = "No manipulation detected within tested parameters"
            overall_verdict = "NO_MANIPULATION_DETECTED"
            assessment_confidence = "Medium" if has_exif_data else "Low"
            assessment_notes.append("No obvious signs of editing or recompression artifacts were found across the evaluated vectors.")
            assessment_notes.append("Absence of detected manipulation is not affirmative proof of authenticity.")

        # Build Confidence Contributors
        contributors = ConfidenceContributors(
            metadata_weight=100 if has_exif_data else 10,
            compression_weight=85 if ela_out else 0,
            noise_weight=95 if noise_out else 0,
            clone_weight=80 if clone_out else 0,
            ocr_weight=90 if doc_out else 0,
            source_verification_weight=25,
        )

        coverage_obj = EvidenceCoverage(
            coverage_percentage=coverage_pct,
            vectors_completed=completed_vectors,
            total_vectors=total_vectors,
            sources=evidence_sources,
        )

        assessment_obj = ForensicAssessment(
            status=assessment_status,
            evidence_coverage_percent=coverage_pct,
            quality_of_evidence=quality_of_evidence,
            assessment_confidence=assessment_confidence,
            observed_characteristics=observed_characteristics,
            notes=assessment_notes,
            mandatory_disclaimer=(
                "This assessment is based solely on the evidence analyzed by CaseMind AI. "
                "Absence of detected manipulation indicators should not be interpreted as proof of authenticity. "
                "Additional evidence or independent forensic examination may change these findings."
            ),
        )

        evidence.status = "ANALYZED"
        await self.evidence_repo.update(evidence)

        # Log Custody Event
        await self.custody_service.log_custody_event(
            evidence_id=evidence.id,
            action="FORENSIC_SCAN",
            actor_name=actor_name,
            notes=f"Forensic evaluation completed. Status: {assessment_status}. Coverage: {coverage_pct}% ({completed_vectors}/{total_vectors} vectors).",
        )

        return ForensicsReportOut(
            evidence_id=evidence.id,
            evidence_number=evidence.evidence_number,
            file_type=evidence.file_type,
            sha256_hash=evidence.sha256_hash,
            integrity_verified=evidence.integrity_status == "VERIFIED",
            exif=exif_out,
            ela=ela_out,
            noise=noise_out,
            clone=clone_out,
            document=doc_out,
            evidence_coverage=coverage_obj,
            confidence_contributors=contributors,
            forensic_assessment=assessment_obj,
            overall_tampering_verdict=overall_verdict,
            forensic_confidence=0.85 if assessment_confidence == "High" else (0.65 if assessment_confidence == "Medium" else 0.45),
            generated_at=datetime.now(timezone.utc),
        )

    async def get_forensics_report(self, evidence_id: str) -> ForensicsReportOut:
        return await self.run_forensic_analysis(evidence_id)
