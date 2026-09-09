import React from 'react';
import {
  FolderKanban,
  ShieldCheck,
  Calendar,
  Tag,
  FileText,
  AlertOctagon,
  Sparkles,
  ArrowRight,
  TrendingUp,
} from 'lucide-react';
import { Case, Evidence } from '../../types';
import { ActiveTab } from '../layout/Sidebar';

interface CaseOverviewProps {
  activeCase: Case;
  evidenceList: Evidence[];
  onNavigateTab: (tab: ActiveTab) => void;
  onUploadClick: () => void;
}

export const CaseOverview: React.FC<CaseOverviewProps> = ({
  activeCase,
  evidenceList,
  onNavigateTab,
  onUploadClick,
}) => {
  return (
    <div className="space-y-6">
      {/* Top Banner Card */}
      <div className="glass-panel-elevated p-6 rounded-2xl border border-surface-border relative overflow-hidden">
        <div className="flex items-start justify-between relative z-10">
          <div className="space-y-2 max-w-3xl">
            <div className="flex items-center space-x-2.5">
              <span className="font-mono text-xs font-bold text-cyber-400 bg-cyber-500/10 px-2.5 py-1 rounded-lg border border-cyber-500/30">
                {activeCase.case_number}
              </span>
              <span className="px-2.5 py-1 text-xs font-mono font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30 rounded-lg">
                PRIORITY: {activeCase.priority}
              </span>
              <span className="px-2.5 py-1 text-xs font-mono font-bold bg-indigo-500/20 text-indigo-400 border border-indigo-500/30 rounded-lg">
                {activeCase.security_clearance}
              </span>
            </div>

            <h1 className="text-2xl font-bold text-white tracking-tight">{activeCase.title}</h1>
            <p className="text-xs text-slate-300 leading-relaxed">{activeCase.description}</p>

            <div className="flex flex-wrap gap-1.5 pt-2">
              {activeCase.tags.map((tag) => (
                <span
                  key={tag}
                  className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-surface-card border border-surface-border text-slate-400"
                >
                  #{tag}
                </span>
              ))}
            </div>
          </div>

          <button
            onClick={onUploadClick}
            className="bg-cyber-500 hover:bg-cyber-400 text-slate-950 font-bold px-4 py-2.5 rounded-xl text-xs shadow-glow transition-all active:scale-95 shrink-0"
          >
            + Add Evidence Item
          </button>
        </div>

        {/* AI Case Synthesis Box */}
        {activeCase.summary_ai && (
          <div className="mt-5 p-4 rounded-xl bg-cyber-950/30 border border-cyber-500/30 space-y-1.5 text-xs text-cyber-200">
            <div className="flex items-center space-x-2 font-mono font-bold text-[11px] text-cyber-400">
              <Sparkles className="w-3.5 h-3.5" />
              <span>AI INVESTIGATIVE SYNTHESIS:</span>
            </div>
            <p className="leading-relaxed">{activeCase.summary_ai}</p>
          </div>
        )}
      </div>

      {/* Quick Launch Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <button
          onClick={() => onNavigateTab('custody')}
          className="glass-panel p-4 rounded-xl border border-surface-border hover:border-emerald-500/40 text-left transition-all group"
        >
          <div className="flex items-center justify-between">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center">
              <ShieldCheck className="w-4 h-4" />
            </div>
            <span className="text-xs font-mono font-bold text-emerald-400">100% INTACT</span>
          </div>
          <div className="font-bold text-sm text-white mt-3 group-hover:text-emerald-300 transition-colors">
            Chain of Custody
          </div>
          <p className="text-[11px] text-slate-400 mt-0.5">Cryptographic SHA-256 audit ledger.</p>
        </button>

        <button
          onClick={() => onNavigateTab('image-forensics')}
          className="glass-panel p-4 rounded-xl border border-surface-border hover:border-rose-500/40 text-left transition-all group"
        >
          <div className="flex items-center justify-between">
            <div className="w-8 h-8 rounded-lg bg-rose-500/20 text-rose-400 flex items-center justify-center">
              <FileText className="w-4 h-4" />
            </div>
            <span className="text-xs font-mono font-bold text-rose-400">ELA SCAN</span>
          </div>
          <div className="font-bold text-sm text-white mt-3 group-hover:text-rose-300 transition-colors">
            Image Forensics
          </div>
          <p className="text-[11px] text-slate-400 mt-0.5">Error level analysis and noise maps.</p>
        </button>

        <button
          onClick={() => onNavigateTab('graph')}
          className="glass-panel p-4 rounded-xl border border-surface-border hover:border-cyan-500/40 text-left transition-all group"
        >
          <div className="flex items-center justify-between">
            <div className="w-8 h-8 rounded-lg bg-cyan-500/20 text-cyan-400 flex items-center justify-center">
              <TrendingUp className="w-4 h-4" />
            </div>
            <span className="text-xs font-mono font-bold text-cyan-400">{activeCase.entity_count} NODES</span>
          </div>
          <div className="font-bold text-sm text-white mt-3 group-hover:text-cyan-300 transition-colors">
            Knowledge Graph
          </div>
          <p className="text-[11px] text-slate-400 mt-0.5">NetworkX suspect centrality matrix.</p>
        </button>

        <button
          onClick={() => onNavigateTab('timeline')}
          className="glass-panel p-4 rounded-xl border border-surface-border hover:border-amber-500/40 text-left transition-all group"
        >
          <div className="flex items-center justify-between">
            <div className="w-8 h-8 rounded-lg bg-amber-500/20 text-amber-400 flex items-center justify-center">
              <Calendar className="w-4 h-4" />
            </div>
            <span className="text-xs font-mono font-bold text-amber-400">{activeCase.timeline_event_count} EVENTS</span>
          </div>
          <div className="font-bold text-sm text-white mt-3 group-hover:text-amber-300 transition-colors">
            Dynamic Timeline
          </div>
          <p className="text-[11px] text-slate-400 mt-0.5">Temporal conflict alerts & chronologies.</p>
        </button>
      </div>

      {/* Case Evidence Ledger Table */}
      <div className="glass-panel rounded-2xl border border-surface-border overflow-hidden">
        <div className="px-6 py-4 border-b border-surface-border flex items-center justify-between">
          <h3 className="text-sm font-bold text-white">Case Evidence Assets ({evidenceList.length})</h3>
          <span className="text-xs font-mono text-slate-400">All Items Sealed</span>
        </div>

        <div className="divide-y divide-surface-border/50">
          {evidenceList.map((ev) => (
            <div key={ev.id} className="p-4 flex items-center justify-between hover:bg-surface-card/40 transition-colors text-xs">
              <div className="flex items-center space-x-3">
                <span className="w-7 h-7 rounded-lg bg-surface-card border border-surface-border flex items-center justify-center font-mono font-bold text-[10px] text-cyber-400">
                  {ev.file_type.slice(0, 3)}
                </span>
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="font-mono font-bold text-cyber-400">{ev.evidence_number}</span>
                    <span className="font-semibold text-slate-200">{ev.title}</span>
                  </div>
                  <div className="text-[11px] text-slate-400">{ev.original_filename} • {ev.source_origin}</div>
                </div>
              </div>

              <div className="flex items-center space-x-4">
                <span className="font-mono text-[11px] text-slate-400 truncate max-w-[140px]" title={ev.sha256_hash}>
                  SHA: {ev.sha256_hash.slice(0, 12)}...
                </span>
                <span className="px-2 py-0.5 rounded-full font-mono text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                  {ev.integrity_status} ✓
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
