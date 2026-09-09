import React, { useState, useEffect } from 'react';
import {
  FileText,
  FileCode2,
  AlertOctagon,
  ShieldCheck,
  CheckCircle,
  Tag,
  Search,
  ExternalLink,
  BookOpen,
} from 'lucide-react';
import { Evidence, ForensicReport } from '../../types';
import { api } from '../../services/api';

interface DocumentForensicsViewProps {
  evidenceList: Evidence[];
}

export const DocumentForensicsView: React.FC<DocumentForensicsViewProps> = ({ evidenceList }) => {
  const docItems = evidenceList.filter((e) => e.file_type === 'PDF' || e.file_type === 'DOCUMENT' || e.file_type === 'TEXT');
  const [selectedEvidence, setSelectedEvidence] = useState<Evidence | null>(docItems[0] || null);
  const [report, setReport] = useState<ForensicReport | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [activeTab, setActiveTab] = useState<'clauses' | 'contradictions' | 'text'>('clauses');

  useEffect(() => {
    if (selectedEvidence) {
      loadReport(selectedEvidence.id);
    }
  }, [selectedEvidence]);

  const loadReport = async (id: string) => {
    try {
      setLoading(true);
      const rep = await api.getForensicReport(id);
      setReport(rep);
    } catch (err) {
      console.error('Failed to load document report:', err);
    } finally {
      setLoading(false);
    }
  };

  if (docItems.length === 0) {
    return (
      <div className="glass-panel p-12 rounded-2xl border border-surface-border text-center">
        <FileCode2 className="w-12 h-12 text-slate-500 mx-auto mb-3" />
        <h3 className="text-base font-bold text-white">No Document Evidence Ingested</h3>
        <p className="text-xs text-slate-400 mt-1 max-w-md mx-auto">
          Ingest a PDF contract, financial ledger, or legal brief into this case to extract clauses, scan for contradictions, and map key entities.
        </p>
      </div>
    );
  }

  const docData = report?.document;

  return (
    <div className="space-y-6">
      {/* Header Selector & Tabs */}
      <div className="glass-panel p-4 rounded-2xl border border-surface-border flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <span className="text-xs font-mono text-slate-400">SELECT DOCUMENT:</span>
          <select
            value={selectedEvidence?.id || ''}
            onChange={(e) => {
              const item = docItems.find((d) => d.id === e.target.value);
              if (item) setSelectedEvidence(item);
            }}
            className="bg-surface-card border border-surface-border text-white text-xs rounded-lg px-3 py-1.5 font-semibold focus:outline-none focus:border-cyber-500"
          >
            {docItems.map((d) => (
              <option key={d.id} value={d.id}>
                [{d.evidence_number}] {d.title}
              </option>
            ))}
          </select>
        </div>

        {/* Tab Buttons */}
        <div className="flex items-center bg-surface-card border border-surface-border p-1 rounded-xl space-x-1 text-xs">
          <button
            onClick={() => setActiveTab('clauses')}
            className={`px-3 py-1 rounded-lg font-medium transition-all ${
              activeTab === 'clauses' ? 'bg-cyber-500 text-slate-950 font-bold shadow-glow' : 'text-slate-400 hover:text-white'
            }`}
          >
            Key Clauses ({docData?.clauses?.length || 0})
          </button>
          <button
            onClick={() => setActiveTab('contradictions')}
            className={`px-3 py-1 rounded-lg font-medium transition-all ${
              activeTab === 'contradictions' ? 'bg-rose-500 text-white font-bold shadow-glow-rose' : 'text-slate-400 hover:text-white'
            }`}
          >
            Contradictions ({docData?.contradictions?.length || 0})
          </button>
          <button
            onClick={() => setActiveTab('text')}
            className={`px-3 py-1 rounded-lg font-medium transition-all ${
              activeTab === 'text' ? 'bg-cyber-500 text-slate-950 font-bold shadow-glow' : 'text-slate-400 hover:text-white'
            }`}
          >
            Extracted Text OCR
          </button>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Active Tab Content */}
        <div className="lg:col-span-2 space-y-4">
          {activeTab === 'clauses' && (
            <div className="space-y-3">
              {docData?.clauses && docData.clauses.length > 0 ? (
                docData.clauses.map((clause) => (
                  <div
                    key={clause.clause_number}
                    className="glass-panel p-4 rounded-xl border border-surface-border space-y-2 hover:border-cyber-500/30 transition-all"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <span className="w-5 h-5 rounded-full bg-cyber-500/20 text-cyber-400 font-mono text-[10px] font-bold flex items-center justify-center">
                          {clause.clause_number}
                        </span>
                        <h4 className="font-bold text-sm text-slate-200">{clause.title}</h4>
                      </div>
                      <span
                        className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded uppercase border ${
                          clause.risk_level === 'CRITICAL'
                            ? 'bg-rose-950/40 border-rose-500/40 text-rose-400'
                            : clause.risk_level === 'HIGH'
                            ? 'bg-amber-950/40 border-amber-500/40 text-amber-400'
                            : 'bg-slate-800 border-slate-700 text-slate-400'
                        }`}
                      >
                        {clause.risk_level} RISK
                      </span>
                    </div>

                    <p className="text-xs text-slate-300 font-mono leading-relaxed bg-surface/60 p-3 rounded-lg border border-surface-border/40">
                      "{clause.text_snippet}"
                    </p>

                    <div className="flex items-center space-x-2 pt-1">
                      <Tag className="w-3 h-3 text-slate-500" />
                      {clause.tags.map((t) => (
                        <span key={t} className="text-[10px] bg-surface-card px-2 py-0.5 rounded text-slate-400 font-mono">
                          #{t}
                        </span>
                      ))}
                    </div>
                  </div>
                ))
              ) : (
                <div className="glass-panel p-8 rounded-xl text-center text-xs text-slate-400">
                  No distinct clauses parsed in this document.
                </div>
              )}
            </div>
          )}

          {activeTab === 'contradictions' && (
            <div className="space-y-4">
              {docData?.contradictions && docData.contradictions.length > 0 ? (
                docData.contradictions.map((c, i) => (
                  <div
                    key={i}
                    className="glass-panel-elevated p-5 rounded-2xl border border-rose-500/40 space-y-3 bg-rose-950/10"
                  >
                    <div className="flex items-center space-x-2 text-rose-400 font-bold text-xs uppercase font-mono">
                      <AlertOctagon className="w-4 h-4 text-rose-400 shrink-0" />
                      <span>HIGH SEVERITY CONTRADICTION DETECTED</span>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                      <div className="bg-surface/80 p-3 rounded-xl border border-surface-border space-y-1">
                        <div className="text-[10px] font-mono text-slate-400 uppercase font-bold">Assertion A ({c.source_a})</div>
                        <div className="font-mono text-slate-200">{c.statement_a}</div>
                      </div>
                      <div className="bg-surface/80 p-3 rounded-xl border border-surface-border space-y-1">
                        <div className="text-[10px] font-mono text-slate-400 uppercase font-bold">Assertion B ({c.source_b})</div>
                        <div className="font-mono text-rose-300 font-semibold">{c.statement_b}</div>
                      </div>
                    </div>

                    <div className="text-xs text-slate-300 font-medium bg-surface/50 p-2.5 rounded-lg">
                      <b>Forensic Analysis:</b> {c.explanation}
                    </div>
                  </div>
                ))
              ) : (
                <div className="glass-panel p-8 rounded-xl text-center text-xs text-slate-400">
                  <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-2" />
                  <span>No internal text or financial sum contradictions detected in this document.</span>
                </div>
              )}
            </div>
          )}

          {activeTab === 'text' && (
            <div className="glass-panel p-5 rounded-2xl border border-surface-border space-y-3">
              <div className="flex items-center justify-between text-xs font-mono text-slate-400">
                <span>OCR Extracted Text Buffer</span>
                <span>{docData?.word_count || 0} Words</span>
              </div>
              <pre className="text-xs font-mono text-slate-300 whitespace-pre-wrap bg-surface/80 p-4 rounded-xl border border-surface-border/60 max-h-96 overflow-y-auto leading-relaxed">
                {docData?.extracted_text_preview || 'No text buffer available.'}
              </pre>
            </div>
          )}
        </div>

        {/* Right Col: Document Metadata & Entities Found */}
        <div className="space-y-4">
          <div className="glass-panel-elevated p-5 rounded-2xl border border-surface-border space-y-3">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono flex items-center space-x-2">
              <BookOpen className="w-4 h-4 text-cyber-400" />
              <span>Document Metadata</span>
            </h4>

            <div className="space-y-2 text-xs divide-y divide-surface-border/40">
              <div className="flex justify-between pt-1.5">
                <span className="text-slate-400">Total Pages:</span>
                <span className="font-mono text-slate-200 font-semibold">{docData?.page_count || 1} Pages</span>
              </div>
              <div className="flex justify-between pt-1.5">
                <span className="text-slate-400">Language Detected:</span>
                <span className="font-mono text-slate-200 uppercase font-semibold">{docData?.language_detected || 'EN'}</span>
              </div>
              <div className="flex justify-between pt-1.5">
                <span className="text-slate-400">Clauses Segmented:</span>
                <span className="font-mono text-cyber-400 font-semibold">{docData?.clauses?.length || 0} Clauses</span>
              </div>
              <div className="flex justify-between pt-1.5">
                <span className="text-slate-400">Contradictions Flagged:</span>
                <span className="font-mono text-rose-400 font-bold">{docData?.contradictions?.length || 0} Flags</span>
              </div>
            </div>
          </div>

          {/* Key Entities Detected */}
          <div className="glass-panel p-5 rounded-2xl border border-surface-border space-y-3">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono">
              Key Tokens & Identifiers
            </h4>

            <div className="flex flex-wrap gap-1.5">
              {docData?.key_entities_found && docData.key_entities_found.length > 0 ? (
                docData.key_entities_found.map((ent, idx) => (
                  <span
                    key={idx}
                    className="text-[11px] font-mono px-2.5 py-1 rounded-lg bg-surface-card border border-surface-border text-slate-300"
                  >
                    {ent}
                  </span>
                ))
              ) : (
                <span className="text-xs text-slate-500 italic">No specific tokens extracted.</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
