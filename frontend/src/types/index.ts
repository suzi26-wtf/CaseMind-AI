export type SecurityClearance = 'UNCLASSIFIED' | 'RESTRICTED' | 'CONFIDENTIAL' | 'SECRET' | 'TOP_SECRET';
export type CaseStatus = 'ACTIVE' | 'IN_PROGRESS' | 'REVIEW' | 'CLOSED' | 'ARCHIVED';
export type Priority = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
export type FileType = 'IMAGE' | 'PDF' | 'DOCUMENT' | 'TEXT' | 'OTHER';
export type IntegrityStatus = 'VERIFIED' | 'TAMPERED' | 'UNCHECKED';

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
  clearance_level: SecurityClearance;
  badge_number: string;
  is_active: boolean;
}

export interface Case {
  id: string;
  case_number: string;
  title: string;
  description: string;
  status: CaseStatus;
  priority: Priority;
  security_clearance: SecurityClearance;
  lead_investigator_id?: string;
  tags: string[];
  incident_date?: string;
  summary_ai?: string;
  created_at: string;
  updated_at: string;
  evidence_count: number;
  entity_count: number;
  timeline_event_count: number;
}

export interface CustodyLog {
  id: string;
  evidence_id: string;
  action: string;
  actor_id?: string;
  actor_name: string;
  timestamp: string;
  recorded_sha256: string;
  notes: string;
  signature_digest: string;
}

export interface IntegrityVerificationResult {
  evidence_id: string;
  original_sha256: string;
  computed_sha256: string;
  is_valid: boolean;
  status: IntegrityStatus;
  verified_at: string;
  message: string;
}

export interface Evidence {
  id: string;
  case_id: string;
  evidence_number: string;
  title: string;
  description: string;
  original_filename: string;
  stored_filename: string;
  file_type: FileType;
  mime_type: string;
  file_size_bytes: number;
  sha256_hash: string;
  source_origin: string;
  status: 'PENDING' | 'PROCESSING' | 'ANALYZED' | 'FAILED';
  integrity_status: IntegrityStatus;
  last_verified_at?: string;
  uploaded_by_id?: string;
  metadata_extracted?: Record<string, any>;
  created_at: string;
  updated_at: string;
  custody_logs?: CustodyLog[];
}

export interface ExifGps {
  latitude?: number;
  longitude?: number;
  altitude?: number;
  address_resolved?: string;
  status?: string;
}

export interface ExifMetadata {
  has_exif: boolean;
  missing_reasons?: string[];
  camera_make?: string;
  camera_model?: string;
  lens_model?: string;
  software?: string;
  original_datetime?: string;
  iso?: number;
  focal_length?: string;
  exposure_time?: string;
  f_number?: string;
  gps?: ExifGps;
  raw_tags?: Record<string, any>;
  editing_software_detected: boolean;
  possible_software_signature?: string;
}

export interface ElaAnalysis {
  ela_image_url: string;
  resave_quality: number;
  difference_scale: number;
  mean_error: number;
  max_error: number;
  std_error?: number;
  block_variance?: number;
  detected_regions_count?: number;
  anomaly_detected: boolean;
  tamper_probability: number;
  verdict: string;
  disclaimer?: string;
  details: string;
}

export interface NoiseAnalysis {
  noise_map_url: string;
  variance_score: number;
  quadrant_variance_ratio: number;
  high_pass_residual: number;
  is_spliced: boolean;
  splice_confidence: number;
  verdict: string;
}

export interface CloneAnalysis {
  clone_map_url: string;
  keypoints_evaluated: number;
  matched_clusters_count: number;
  clone_detected: boolean;
  confidence_score: number;
  verdict: string;
}

export interface DocumentClause {
  clause_number: number;
  title: string;
  text_snippet: string;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  category: string;
  tags: string[];
}

export interface DocumentContradiction {
  statement_a: string;
  statement_b: string;
  source_a: string;
  source_b: string;
  severity: string;
  explanation: string;
}

export interface DocumentAnalysis {
  page_count: number;
  word_count: number;
  extracted_text_preview: string;
  full_text_available: boolean;
  clauses: DocumentClause[];
  contradictions: DocumentContradiction[];
  key_entities_found: string[];
  language_detected: string;
}

export interface EvidenceSourceStatus {
  name: string;
  status: 'COMPLETED' | 'MISSING' | 'INCONCLUSIVE' | 'ANOMALY';
  summary: string;
  icon_type: string;
}

export interface EvidenceCoverage {
  coverage_percentage: number;
  vectors_completed: number;
  total_vectors: number;
  sources: EvidenceSourceStatus[];
}

export interface ConfidenceContributors {
  metadata_weight: number;
  compression_weight: number;
  noise_weight: number;
  clone_weight: number;
  ocr_weight: number;
  source_verification_weight: number;
}

export interface ObservedCharacteristic {
  indicator: string;
  status: 'PRESENT' | 'ABSENT' | 'NOT_APPLICABLE';
  interpretation: string;
}

export interface ForensicAssessment {
  status: string;
  evidence_coverage_percent: number;
  quality_of_evidence: 'High' | 'Medium' | 'Low' | 'Degraded';
  assessment_confidence: 'High' | 'Medium' | 'Low';
  observed_characteristics: ObservedCharacteristic[];
  notes: string[];
  mandatory_disclaimer: string;
}

export interface ForensicReport {
  evidence_id: string;
  evidence_number: string;
  file_type: string;
  sha256_hash: string;
  integrity_verified: boolean;
  exif?: ExifMetadata;
  ela?: ElaAnalysis;
  noise?: NoiseAnalysis;
  clone?: CloneAnalysis;
  document?: DocumentAnalysis;
  evidence_coverage: EvidenceCoverage;
  confidence_contributors: ConfidenceContributors;
  forensic_assessment: ForensicAssessment;
  overall_tampering_verdict: string;
  forensic_confidence: number;
  generated_at: string;
}

export interface InvestigationNote {
  id: string;
  case_id: string;
  evidence_id?: string;
  title: string;
  content: string;
  tags: string[];
  source_type: string;
  is_pinned: boolean;
  linked_algorithms: string[];
  created_at: string;
  updated_at: string;
}

export interface GraphNode {
  id: string;
  label: string;
  type: string;
  category: string;
  role: string;
  confidence: number;
  mentions: number;
  degree: number;
  betweenness: number;
  metadata?: Record<string, any>;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  label: string;
  relation_type: string;
  weight: number;
  confidence: number;
  evidence_ids?: string[];
}

export interface KnowledgeGraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
  total_nodes: number;
  total_edges: number;
  key_suspects: string[];
  high_centrality_nodes: Array<{
    id: string;
    label: string;
    type: string;
    betweenness: number;
    degree: number;
  }>;
}

export interface TimelineEvent {
  id: string;
  case_id: string;
  evidence_id?: string;
  event_timestamp: string;
  title: string;
  description: string;
  category: string;
  location?: string;
  actor_names: string[];
  confidence_score: number;
  source_label: string;
  is_conflicting: boolean;
  conflict_details?: string;
  created_at: string;
  updated_at: string;
}

export interface TimelineSummary {
  total_events: number;
  categories_breakdown: Record<string, number>;
  conflict_count: number;
  date_range_start?: string;
  date_range_end?: string;
  events: TimelineEvent[];
}

export interface ChatMessage {
  id: string;
  case_id: string;
  sender: 'USER' | 'ASSISTANT' | 'SYSTEM';
  content: string;
  reasoning_steps: string[];
  cited_evidence_ids: string[];
  confidence_score: number;
  alternative_hypotheses: string[];
  prompt_used?: string;
  model_name: string;
  token_count: number;
  latency_ms: number;
  created_at: string;
}

export interface RetrievedEvidenceSnippet {
  evidence_id: string;
  evidence_number: string;
  title: string;
  file_type: string;
  snippet: string;
  relevance_score: number;
  sha256_hash: string;
}

export interface ConfidenceFactor {
  factor_name: string;
  weight: number;
  score: number;
  rationale: string;
}

export interface ExplainabilityTelemetry {
  message_id: string;
  case_id: string;
  model_used: string;
  latency_ms: number;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  system_prompt_preview: string;
  user_prompt_sent: string;
  retrieved_evidence: RetrievedEvidenceSnippet[];
  chain_of_thought: string[];
  confidence_breakdown: ConfidenceFactor[];
  overall_confidence: number;
  alternative_possibilities: string[];
  chain_of_custody_verified: boolean;
}

export interface Report {
  id: string;
  case_id: string;
  title: string;
  report_type: string;
  format: 'PDF' | 'MARKDOWN' | 'HTML' | 'JSON';
  file_path?: string;
  download_url?: string;
  content: string;
  generated_by: string;
  is_final: boolean;
  created_at: string;
}

export interface Mission {
  id: string;
  stars: number;
  title: string;
  description: string;
  estimated_impact: string;
  estimated_time: string;
  rationale: string;
  status: 'PENDING' | 'EXECUTED' | 'RESOLVED';
  action_type: string;
  linked_evidence_ids: string[];
  execution_result?: string;
}

export interface CaseHypothesis {
  id: string;
  title: string;
  description: string;
  probability_percent: number;
  evidence_strength_stars: number;
  corroborating_evidence_ids: string[];
  contradicting_evidence_ids: string[];
  primary_arguments: string[];
  status: 'LEADING' | 'ACTIVE' | 'DISPROVED';
}

export interface BlindSpot {
  id: string;
  title: string;
  description: string;
  risk_level: 'CRITICAL' | 'HIGH' | 'MEDIUM';
  recommended_acquisition: string;
}

export interface DetectiveLead {
  id: string;
  title: string;
  description: string;
  confidence: 'High' | 'Medium' | 'Low';
  discovered_at: string;
  recommended_mission_id?: string;
}

export interface CaseProgressVitals {
  progress_percentage: number;
  evidence_collected: number;
  evidence_target: number;
  entities_count: number;
  relationships_count: number;
  contradictions_count: number;
  blind_spots_count: number;
  hypotheses_count: number;
}

export interface MissionBrief {
  summary: string;
  mission_confidence: number;
  primary_conflict: string;
  key_suspects: string[];
  primary_jurisdictions: string[];
}

export interface InvestigationWallLink {
  source_entity: string;
  target_entity: string;
  relationship_label: string;
  explanation: string;
  confidence: string;
  cited_evidence_title: string;
  cited_evidence_snippet: string;
  detected_by: string[];
}

export interface MissionControlData {
  case_id: string;
  case_number: string;
  title: string;
  status: string;
  security_clearance: string;
  lead_investigator_name: string;
  ai_detective_partner: string;
  mission_brief: MissionBrief;
  progress_vitals: CaseProgressVitals;
  active_missions: Mission[];
  hypotheses: CaseHypothesis[];
  blind_spots: BlindSpot[];
  recent_leads: DetectiveLead[];
  wall_links: InvestigationWallLink[];
  generated_at: string;
}
