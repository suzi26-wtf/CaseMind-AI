import {
  Case,
  Evidence,
  CustodyLog,
  IntegrityVerificationResult,
  ForensicReport,
  KnowledgeGraphData,
  TimelineSummary,
  TimelineEvent,
  ChatMessage,
  ExplainabilityTelemetry,
  Report,
} from '../types';

const API_BASE = '/api/v1';

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let errorDetail = 'API request failed';
    try {
      const errJson = await response.json();
      errorDetail = errJson.message || errJson.detail || errorDetail;
    } catch {
      errorDetail = `HTTP ${response.status}: ${response.statusText}`;
    }
    throw new Error(errorDetail);
  }
  return response.json();
}

export const api = {
  // Cases
  async getCases(status?: string): Promise<Case[]> {
    const url = status ? `${API_BASE}/cases?status=${encodeURIComponent(status)}` : `${API_BASE}/cases`;
    const res = await fetch(url);
    return handleResponse<Case[]>(res);
  },

  async getCase(id: string): Promise<Case> {
    const res = await fetch(`${API_BASE}/cases/${id}`);
    return handleResponse<Case>(res);
  },

  async createCase(data: Partial<Case>): Promise<Case> {
    const res = await fetch(`${API_BASE}/cases`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return handleResponse<Case>(res);
  },

  // Evidence & Chain of Custody
  async getEvidenceByCase(caseId: string): Promise<Evidence[]> {
    const res = await fetch(`${API_BASE}/evidence/case/${caseId}`);
    return handleResponse<Evidence[]>(res);
  },

  async getEvidence(evidenceId: string): Promise<Evidence> {
    const res = await fetch(`${API_BASE}/evidence/${evidenceId}`);
    return handleResponse<Evidence>(res);
  },

  async uploadEvidence(
    caseId: string,
    file: File,
    title?: string,
    description?: string,
    sourceOrigin?: string
  ): Promise<Evidence> {
    const formData = new FormData();
    formData.append('case_id', caseId);
    formData.append('file', file);
    if (title) formData.append('title', title);
    if (description) formData.append('description', description);
    if (sourceOrigin) formData.append('source_origin', sourceOrigin);
    formData.append('run_ai_pipeline', 'true');

    const res = await fetch(`${API_BASE}/evidence/upload`, {
      method: 'POST',
      body: formData,
    });
    return handleResponse<Evidence>(res);
  },

  async getCustodyHistory(evidenceId: string): Promise<CustodyLog[]> {
    const res = await fetch(`${API_BASE}/evidence/${evidenceId}/custody`);
    return handleResponse<CustodyLog[]>(res);
  },

  async verifyEvidenceIntegrity(evidenceId: string): Promise<IntegrityVerificationResult> {
    const res = await fetch(`${API_BASE}/evidence/${evidenceId}/verify-integrity`, {
      method: 'POST',
    });
    return handleResponse<IntegrityVerificationResult>(res);
  },

  // Forensics
  async getForensicReport(evidenceId: string): Promise<ForensicReport> {
    const res = await fetch(`${API_BASE}/forensics/${evidenceId}`);
    return handleResponse<ForensicReport>(res);
  },

  async rerunForensics(evidenceId: string): Promise<ForensicReport> {
    const res = await fetch(`${API_BASE}/forensics/${evidenceId}/rerun`, {
      method: 'POST',
    });
    return handleResponse<ForensicReport>(res);
  },

  // Knowledge Graph
  async getKnowledgeGraph(caseId: string): Promise<KnowledgeGraphData> {
    const res = await fetch(`${API_BASE}/graph/${caseId}`);
    return handleResponse<KnowledgeGraphData>(res);
  },

  // Timeline
  async getTimeline(caseId: string, category?: string, conflictsOnly: boolean = false): Promise<TimelineSummary> {
    let url = `${API_BASE}/timeline/${caseId}?conflicts_only=${conflictsOnly}`;
    if (category) url += `&category=${encodeURIComponent(category)}`;
    const res = await fetch(url);
    return handleResponse<TimelineSummary>(res);
  },

  async addTimelineEvent(data: Partial<TimelineEvent>): Promise<TimelineEvent> {
    const res = await fetch(`${API_BASE}/timeline/event`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return handleResponse<TimelineEvent>(res);
  },

  // AI Copilot & Chat
  async sendChatMessage(caseId: string, message: string, focusEvidenceIds: string[] = []): Promise<ChatMessage> {
    const res = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        case_id: caseId,
        message,
        focus_evidence_ids: focusEvidenceIds,
      }),
    });
    return handleResponse<ChatMessage>(res);
  },

  async getChatHistory(caseId: string): Promise<ChatMessage[]> {
    const res = await fetch(`${API_BASE}/chat/history/${caseId}`);
    return handleResponse<ChatMessage[]>(res);
  },

  // Explainability
  async getExplainability(messageId: string): Promise<ExplainabilityTelemetry> {
    const res = await fetch(`${API_BASE}/explainability/${messageId}`);
    return handleResponse<ExplainabilityTelemetry>(res);
  },

  // Reports
  async generateReport(caseId: string, title: string, format: 'PDF' | 'MARKDOWN' | 'HTML' | 'JSON' = 'PDF'): Promise<Report> {
    const res = await fetch(`${API_BASE}/reports/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        case_id: caseId,
        title,
        report_type: 'EXECUTIVE_DOSSIER',
        format,
      }),
    });
    return handleResponse<Report>(res);
  },

  async getReports(caseId: string): Promise<Report[]> {
    const res = await fetch(`${API_BASE}/reports/case/${caseId}`);
    return handleResponse<Report[]>(res);
  },

  // Investigation Notes & Hypothesis Builder
  async getNotes(caseId: string): Promise<import('../types').InvestigationNote[]> {
    const res = await fetch(`${API_BASE}/notes/case/${caseId}`);
    return handleResponse<import('../types').InvestigationNote[]>(res);
  },

  async createNote(data: {
    case_id: string;
    evidence_id?: string;
    title: string;
    content: string;
    tags?: string[];
    source_type?: string;
    is_pinned?: boolean;
    linked_algorithms?: string[];
  }): Promise<import('../types').InvestigationNote> {
    const res = await fetch(`${API_BASE}/notes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return handleResponse<import('../types').InvestigationNote>(res);
  },

  async updateNote(
    noteId: string,
    data: Partial<import('../types').InvestigationNote>
  ): Promise<import('../types').InvestigationNote> {
    const res = await fetch(`${API_BASE}/notes/${noteId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return handleResponse<import('../types').InvestigationNote>(res);
  },

  async deleteNote(noteId: string): Promise<boolean> {
    const res = await fetch(`${API_BASE}/notes/${noteId}`, {
      method: 'DELETE',
    });
    const data = await handleResponse<{ status: string; deleted: boolean }>(res);
    return data.deleted;
  },

  // Mission Control & Intelligence
  async getMissionControl(caseId: string): Promise<import('../types').MissionControlData> {
    const res = await fetch(`${API_BASE}/intelligence/case/${caseId}/mission-control`);
    return handleResponse<import('../types').MissionControlData>(res);
  },

  async executeMission(caseId: string, missionId: string): Promise<{ mission_id: string; status: string; execution_result: string; note_created_id: string; timestamp: string }> {
    const res = await fetch(`${API_BASE}/intelligence/case/${caseId}/missions/${missionId}/execute`, {
      method: 'POST',
    });
    return handleResponse<{ mission_id: string; status: string; execution_result: string; note_created_id: string; timestamp: string }>(res);
  },
};
