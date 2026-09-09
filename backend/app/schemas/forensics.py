from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class ExifGps(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    altitude: Optional[float] = None
    address_resolved: Optional[str] = None
    status: str = "Not Present / No Geotagging"


class ExifMetadata(BaseModel):
    has_exif: bool = False
    missing_reasons: List[str] = Field(default_factory=list)
    camera_make: Optional[str] = None
    camera_model: Optional[str] = None
    lens_model: Optional[str] = None
    software: Optional[str] = None
    original_datetime: Optional[datetime] = None
    iso: Optional[int] = None
    focal_length: Optional[str] = None
    exposure_time: Optional[str] = None
    f_number: Optional[str] = None
    gps: Optional[ExifGps] = None
    raw_tags: Dict[str, Any] = Field(default_factory=dict)
    editing_software_detected: bool = False
    possible_software_signature: Optional[str] = None


class ElaAnalysis(BaseModel):
    ela_image_url: str
    resave_quality: int = 90
    difference_scale: int = 15
    mean_error: float
    max_error: float
    std_error: float = 0.0
    block_variance: float = 0.0
    detected_regions_count: int = 0
    anomaly_detected: bool
    tamper_probability: float  # 0.0 to 1.0
    verdict: str
    disclaimer: str = "No obvious JPEG recompression inconsistencies detected. This is NOT proof of authenticity."
    details: str = ""


class NoiseAnalysis(BaseModel):
    noise_map_url: str
    variance_score: float
    quadrant_variance_ratio: float = 1.0
    high_pass_residual: float
    is_spliced: bool
    splice_confidence: float
    verdict: str


class CloneAnalysis(BaseModel):
    clone_map_url: str
    keypoints_evaluated: int
    matched_clusters_count: int
    clone_detected: bool
    confidence_score: float
    verdict: str


class DocumentClause(BaseModel):
    clause_number: int
    title: str
    text_snippet: str
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    category: str
    tags: List[str] = Field(default_factory=list)


class DocumentContradiction(BaseModel):
    statement_a: str
    statement_b: str
    source_a: str
    source_b: str
    severity: str
    explanation: str


class DocumentAnalysis(BaseModel):
    page_count: int
    word_count: int
    extracted_text_preview: str
    full_text_available: bool = True
    clauses: List[DocumentClause] = Field(default_factory=list)
    contradictions: List[DocumentContradiction] = Field(default_factory=list)
    key_entities_found: List[str] = Field(default_factory=list)
    language_detected: str = "en"


class EvidenceSourceStatus(BaseModel):
    name: str
    status: str  # COMPLETED, MISSING, INCONCLUSIVE, ANOMALY
    summary: str
    icon_type: str


class EvidenceCoverage(BaseModel):
    coverage_percentage: int  # e.g. 86
    vectors_completed: int  # e.g. 6
    total_vectors: int  # e.g. 7
    sources: List[EvidenceSourceStatus] = Field(default_factory=list)


class ConfidenceContributors(BaseModel):
    metadata_weight: int = 100  # 0 - 100
    compression_weight: int = 85
    noise_weight: int = 95
    clone_weight: int = 80
    ocr_weight: int = 90
    source_verification_weight: int = 40


class ObservedCharacteristic(BaseModel):
    indicator: str
    status: str  # PRESENT, ABSENT, NOT_APPLICABLE
    interpretation: str


class ForensicAssessment(BaseModel):
    status: str  # "No manipulation detected", "Manipulation indicators detected", "Inconclusive / Insufficient evidence"
    evidence_coverage_percent: int
    quality_of_evidence: str  # "High", "Medium", "Low", "Degraded"
    assessment_confidence: str  # "High", "Medium", "Low"
    observed_characteristics: List[ObservedCharacteristic] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)
    mandatory_disclaimer: str = (
        "This assessment is based solely on the evidence analyzed by CaseMind AI. "
        "Absence of detected manipulation indicators should not be interpreted as proof of authenticity. "
        "Additional evidence or independent forensic examination may change these findings."
    )


class ForensicsReportOut(BaseModel):
    evidence_id: str
    evidence_number: str
    file_type: str
    sha256_hash: str
    integrity_verified: bool
    exif: Optional[ExifMetadata] = None
    ela: Optional[ElaAnalysis] = None
    noise: Optional[NoiseAnalysis] = None
    clone: Optional[CloneAnalysis] = None
    document: Optional[DocumentAnalysis] = None
    evidence_coverage: EvidenceCoverage
    confidence_contributors: ConfidenceContributors
    forensic_assessment: ForensicAssessment
    overall_tampering_verdict: str = "NO_MANIPULATION_DETECTED"  # NO_MANIPULATION_DETECTED, SUSPICIOUS, LIKELY_ALTERED, INCONCLUSIVE
    forensic_confidence: float = 0.85
    generated_at: datetime
