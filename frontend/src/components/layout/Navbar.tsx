import React from 'react';
import { Shield, ShieldAlert, FileText, ChevronDown, CheckCircle2, User, Database } from 'lucide-react';
import { Case } from '../../types';

interface NavbarProps {
  cases: Case[];
  activeCase: Case | null;
  onSelectCase: (c: Case) => void;
  onOpenNewCase: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  cases,
  activeCase,
  onSelectCase,
  onOpenNewCase,
}) => {
  return (
    <header className="h-16 border-b border-surface-border bg-surface/90 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-40">
      {/* Brand & Tagline */}
      <div className="flex items-center space-x-4">
        <div className="flex items-center space-x-2.5">
          <div className="w-9 h-9 rounded-lg bg-cyber-500/10 border border-cyber-500/30 flex items-center justify-center shadow-glow">
            <Shield className="w-5 h-5 text-cyber-400" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-bold tracking-tight text-white text-base">CASEMIND</span>
              <span className="px-1.5 py-0.5 text-[10px] font-mono font-semibold tracking-wider uppercase bg-cyber-500/20 text-cyber-400 border border-cyber-500/30 rounded">
                AI FORENSICS v1.0
              </span>
            </div>
            <p className="text-[11px] text-slate-400 font-medium">Digital Investigation & Multimedia Provenance</p>
          </div>
        </div>

        <div className="h-6 w-px bg-surface-border" />

        {/* Case Switcher Dropdown */}
        <div className="relative group">
          <button className="flex items-center space-x-2 bg-surface-card hover:bg-surface-card-hover border border-surface-border px-3 py-1.5 rounded-lg text-sm transition-all duration-150">
            <FileText className="w-4 h-4 text-cyber-400" />
            <span className="font-mono text-xs font-semibold text-slate-200">
              {activeCase ? activeCase.case_number : 'Select Case'}
            </span>
            <span className="text-xs text-slate-400 max-w-[200px] truncate">
              {activeCase ? activeCase.title : ''}
            </span>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400 ml-1" />
          </button>

          <div className="absolute left-0 top-full mt-1 w-80 bg-surface-card-hover border border-surface-border rounded-xl shadow-glass opacity-0 pointer-events-none group-hover:opacity-100 group-hover:pointer-events-auto transition-all duration-150 z-50 p-1.5">
            <div className="px-2.5 py-1.5 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
              Active Investigation Dossiers
            </div>
            {cases.map((c) => (
              <button
                key={c.id}
                onClick={() => onSelectCase(c)}
                className={`w-full text-left px-3 py-2 rounded-lg text-xs flex items-center justify-between transition-colors ${
                  activeCase?.id === c.id
                    ? 'bg-cyber-500/15 text-cyber-400 border border-cyber-500/30'
                    : 'text-slate-300 hover:bg-surface-card hover:text-white'
                }`}
              >
                <div className="truncate mr-2">
                  <div className="font-mono font-bold">{c.case_number}</div>
                  <div className="truncate text-[11px] text-slate-400">{c.title}</div>
                </div>
                <span className={`px-1.5 py-0.5 text-[9px] font-semibold rounded uppercase ${
                  c.priority === 'CRITICAL' ? 'bg-rose-500/20 text-rose-400' : 'bg-amber-500/20 text-amber-400'
                }`}>
                  {c.priority}
                </span>
              </button>
            ))}
            <div className="border-t border-surface-border mt-1 pt-1">
              <button
                onClick={onOpenNewCase}
                className="w-full text-left px-3 py-1.5 rounded-lg text-xs text-cyber-400 hover:bg-cyber-500/10 font-medium flex items-center space-x-1.5"
              >
                <span>+ Create New Investigation</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Right Clearance & Telemetry Badge */}
      <div className="flex items-center space-x-4">
        {/* Clearance Pill */}
        {activeCase && (
          <div className={`flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold tracking-wide border ${
            activeCase.security_clearance.includes('TOP')
              ? 'bg-rose-950/40 border-rose-500/40 text-rose-300 shadow-glow-rose'
              : 'bg-indigo-950/40 border-indigo-500/40 text-indigo-300'
          }`}>
            <ShieldAlert className="w-3.5 h-3.5" />
            <span>{activeCase.security_clearance} // NOFORN</span>
          </div>
        )}

        {/* System Health */}
        <div className="flex items-center space-x-1.5 text-xs text-slate-400 font-mono">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse-slow"></span>
          <span>SYSTEM ONLINE</span>
        </div>

        {/* Investigator Badge */}
        <div className="flex items-center space-x-2 bg-surface-card border border-surface-border px-3 py-1 rounded-lg">
          <div className="w-6 h-6 rounded-full bg-slate-700 flex items-center justify-center text-xs font-bold text-slate-200">
            <User className="w-3.5 h-3.5" />
          </div>
          <div className="text-left">
            <div className="text-xs font-semibold text-slate-200 leading-tight">Agent S. Vance</div>
            <div className="text-[10px] font-mono text-cyber-400 leading-tight">BADGE #FED-8849</div>
          </div>
        </div>
      </div>
    </header>
  );
};
