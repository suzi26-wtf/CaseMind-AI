import React, { useState, useEffect } from 'react';
import {
  FileSpreadsheet,
  Download,
  FileText,
  CheckCircle,
  RefreshCw,
  Sparkles,
  ShieldCheck,
  Printer,
  Eye,
} from 'lucide-react';
import { Report, Case } from '../../types';
import { api } from '../../services/api';

interface ReportStudioViewProps {
  activeCase: Case;
}

export const ReportStudioView: React.FC<ReportStudioViewProps> = ({ activeCase }) => {
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [generating, setGenerating] = useState<boolean>(false);
  const [reportTitle, setReportTitle] = useState<string>(
    `Executive Forensic Dossier — ${activeCase.case_number}`
  );
  const [format, setFormat] = useState<'PDF' | 'MARKDOWN' | 'JSON'>('PDF');
  const [selectedReport, setSelectedReport] = useState<Report | null>(null);

  useEffect(() => {
    loadReports();
  }, [activeCase.id]);

  const loadReports = async () => {
    try {
      setLoading(true);
      const list = await api.getReports(activeCase.id);
      setReports(list);
      if (list.length > 0 && !selectedReport) {
        setSelectedReport(list[0]);
      }
    } catch (err) {
      console.error('Failed to load reports:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateReport = async () => {
    try {
      setGenerating(true);
      const rep = await api.generateReport(activeCase.id, reportTitle, format);
      setReports((prev) => [rep, ...prev]);
      setSelectedReport(rep);
    } catch (err) {
      console.error('Report generation failed:', err);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="glass-panel p-5 rounded-2xl border border-surface-border flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded-xl bg-cyber-500/20 border border-cyber-500/30 flex items-center justify-center shadow-glow">
            <FileSpreadsheet className="w-5 h-5 text-cyber-400" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white flex items-center space-x-2">
              <span>Executive Forensic Dossier & Report Studio</span>
              <span className="px-2 py-0.5 text-[10px] font-mono bg-cyber-500/20 text-cyber-400 border border-cyber-500/30 rounded font-semibold">
                REPORTLAB ENGINE
              </span>
            </h3>
            <p className="text-[11px] text-slate-400">
              Generate defense-grade Executive PDF Dossiers, Chain of Custody Certifications, and exportable Markdown summaries.
            </p>
          </div>
        </div>

        <button
          onClick={loadReports}
          className="p-2 rounded-lg bg-surface-card hover:bg-surface-card-hover border border-surface-border text-slate-300 hover:text-white"
          title="Refresh Reports"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Col: Generator Form */}
        <div className="space-y-4">
          <div className="glass-panel-elevated p-5 rounded-2xl border border-surface-border space-y-4">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono flex items-center space-x-1.5">
              <Sparkles className="w-4 h-4 text-cyber-400" />
              <span>Dossier Configuration</span>
            </h4>

            <div className="space-y-3 text-xs">
              <div>
                <label className="text-slate-400 block mb-1">Dossier Title:</label>
                <input
                  type="text"
                  value={reportTitle}
                  onChange={(e) => setReportTitle(e.target.value)}
                  className="w-full bg-surface-card border border-surface-border rounded-lg px-3 py-2 text-white font-medium focus:outline-none focus:border-cyber-500"
                />
              </div>

              <div>
                <label className="text-slate-400 block mb-1">Export Format:</label>
                <div className="grid grid-cols-3 gap-2">
                  {(['PDF', 'MARKDOWN', 'JSON'] as const).map((fmt) => (
                    <button
                      key={fmt}
                      onClick={() => setFormat(fmt)}
                      className={`py-2 rounded-lg text-xs font-mono font-bold transition-all ${
                        format === fmt
                          ? 'bg-cyber-500 text-slate-950 shadow-glow'
                          : 'bg-surface-card border border-surface-border text-slate-400 hover:text-white'
                      }`}
                    >
                      {fmt}
                    </button>
                  ))}
                </div>
              </div>

              {/* Included Sections */}
              <div className="space-y-1.5 pt-2">
                <label className="text-slate-400 block mb-1">Included Certified Sections:</label>
                <div className="space-y-1 text-slate-300">
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                    <span>Executive Summary & Clearance Badge</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                    <span>SHA-256 Chain of Custody & Evidence Ledger</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                    <span>Named Entity Centrality Matrix</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                    <span>Chronological Event Timeline</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                    <span>Examiner Legal Certification Block</span>
                  </div>
                </div>
              </div>

              <button
                onClick={handleGenerateReport}
                disabled={generating}
                className="w-full mt-2 bg-gradient-to-r from-cyber-600 to-cyber-500 hover:from-cyber-500 hover:to-cyber-400 text-slate-950 font-bold py-2.5 rounded-xl transition-all shadow-glow flex items-center justify-center space-x-2 disabled:opacity-50"
              >
                {generating ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    <span>Compiling ReportLab Dossier...</span>
                  </>
                ) : (
                  <>
                    <Printer className="w-4 h-4" />
                    <span>Generate Certified Dossier</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Past Generated Reports List */}
          <div className="glass-panel p-5 rounded-2xl border border-surface-border space-y-3">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono">
              Archived Dossiers ({reports.length})
            </h4>

            <div className="space-y-2 max-h-56 overflow-y-auto">
              {reports.map((r) => (
                <div
                  key={r.id}
                  onClick={() => setSelectedReport(r)}
                  className={`p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                    selectedReport?.id === r.id
                      ? 'bg-cyber-500/15 border-cyber-500/40 text-cyber-200'
                      : 'bg-surface-card border-surface-border hover:bg-surface-card-hover text-slate-300'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold truncate max-w-[180px]">{r.title}</span>
                    <span className="px-1.5 py-0.5 text-[9px] font-mono font-bold bg-slate-800 text-cyber-400 rounded">
                      {r.format}
                    </span>
                  </div>
                  <div className="text-[10px] text-slate-400 mt-1">
                    {new Date(r.created_at).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right 2 Cols: Report Previewer */}
        <div className="lg:col-span-2 space-y-4">
          <div className="glass-panel p-6 rounded-2xl border border-surface-border min-h-[500px] flex flex-col justify-between">
            {selectedReport ? (
              <div className="space-y-4 flex-1">
                <div className="flex items-center justify-between pb-4 border-b border-surface-border">
                  <div>
                    <h3 className="font-bold text-base text-white">{selectedReport.title}</h3>
                    <div className="text-xs text-slate-400 flex items-center space-x-2 mt-0.5">
                      <span>Format: {selectedReport.format}</span>
                      <span>•</span>
                      <span>Certified by {selectedReport.generated_by}</span>
                      <span>•</span>
                      <span>{new Date(selectedReport.created_at).toLocaleString()}</span>
                    </div>
                  </div>

                  {selectedReport.download_url && (
                    <a
                      href={selectedReport.download_url}
                      download
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center space-x-1.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold px-4 py-2 rounded-xl text-xs transition-all shadow-glow-emerald"
                    >
                      <Download className="w-4 h-4" />
                      <span>Download {selectedReport.format}</span>
                    </a>
                  )}
                </div>

                {/* Preview Box */}
                <div className="bg-surface/80 p-5 rounded-xl border border-surface-border font-mono text-xs text-slate-300 whitespace-pre-wrap max-h-[420px] overflow-y-auto leading-relaxed">
                  {selectedReport.content}
                </div>
              </div>
            ) : (
              <div className="text-center py-24 text-slate-500 text-xs">
                Select a dossier from the archive or click "Generate Certified Dossier" to create one.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
