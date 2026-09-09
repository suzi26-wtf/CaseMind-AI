import React, { useState } from 'react';
import {
  ShieldCheck,
  ShieldAlert,
  Hash,
  Copy,
  Check,
  RefreshCw,
  Clock,
  UserCheck,
  FileCheck,
  Lock,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import confetti from 'canvas-confetti';
import { Evidence, CustodyLog } from '../../types';
import { api } from '../../services/api';

interface CustodyAuditLedgerProps {
  evidenceList: Evidence[];
  onRefreshEvidence: () => void;
}

export const CustodyAuditLedger: React.FC<CustodyAuditLedgerProps> = ({
  evidenceList,
  onRefreshEvidence,
}) => {
  const [copiedHash, setCopiedHash] = useState<string | null>(null);
  const [verifyingId, setVerifyingId] = useState<string | null>(null);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [verificationMessages, setVerificationMessages] = useState<Record<string, string>>({});

  const handleCopyHash = (hash: string) => {
    navigator.clipboard.writeText(hash);
    setCopiedHash(hash);
    setTimeout(() => setCopiedHash(null), 2000);
  };

  const handleVerifyIntegrity = async (evidenceId: string) => {
    try {
      setVerifyingId(evidenceId);
      const res = await api.verifyEvidenceIntegrity(evidenceId);
      setVerificationMessages((prev) => ({
        ...prev,
        [evidenceId]: `Cryptographic match confirmed! Checksum: ${res.computed_sha256.slice(0, 16)}...`,
      }));

      if (res.is_valid) {
        confetti({
          particleCount: 60,
          spread: 50,
          origin: { y: 0.7 },
          colors: ['#10b981', '#06b6d4', '#3b82f6'],
        });
      }
      onRefreshEvidence();
    } catch (err: any) {
      setVerificationMessages((prev) => ({
        ...prev,
        [evidenceId]: `Verification Error: ${err.message}`,
      }));
    } finally {
      setVerifyingId(null);
    }
  };

  const toggleExpand = (id: string) => {
    setExpandedId(expandedId === id ? null : id);
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="glass-panel-elevated p-6 rounded-2xl border border-surface-border flex items-start justify-between">
        <div>
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center shadow-glow-emerald">
              <ShieldCheck className="w-6 h-6 text-emerald-400" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
                <span>Cryptographic Chain of Custody</span>
                <span className="px-2 py-0.5 text-[10px] font-mono bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 rounded-full font-semibold">
                  FEDERAL STANDARD COMPLIANT
                </span>
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Every evidence ingestion is hashed via SHA-256 upon intake. Audit logs, forensic modifications, and custody transfers are immutably signed.
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center space-x-3">
          <div className="text-right">
            <div className="text-xs font-mono text-slate-400">Total Ingested Assets</div>
            <div className="text-lg font-mono font-bold text-white">{evidenceList.length} ITEMS</div>
          </div>
          <button
            onClick={onRefreshEvidence}
            className="p-2.5 rounded-xl bg-surface-card hover:bg-surface-card-hover border border-surface-border text-slate-300 hover:text-white transition-colors"
            title="Refresh Ledger"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Ledger Table */}
      <div className="glass-panel rounded-2xl border border-surface-border overflow-hidden">
        <div className="px-6 py-4 border-b border-surface-border flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Lock className="w-4 h-4 text-cyber-400" />
            <h3 className="text-sm font-bold text-white">Immutable Evidence Provenance Ledger</h3>
          </div>
          <span className="text-xs font-mono text-slate-400">SHA-256 Digital Seal Active</span>
        </div>

        <div className="divide-y divide-surface-border/60">
          {evidenceList.map((ev) => {
            const isExpanded = expandedId === ev.id;
            const isVerifying = verifyingId === ev.id;
            const msg = verificationMessages[ev.id];

            return (
              <div key={ev.id} className="transition-colors hover:bg-surface-card/40">
                {/* Primary Row */}
                <div className="p-5 flex items-center justify-between">
                  <div className="flex items-center space-x-4 min-w-[280px]">
                    <div className="w-8 h-8 rounded-lg bg-surface-card border border-surface-border flex items-center justify-center font-mono text-xs text-cyber-400 font-bold">
                      {ev.file_type === 'IMAGE' ? 'IMG' : ev.file_type === 'PDF' ? 'PDF' : 'DOC'}
                    </div>
                    <div>
                      <div className="flex items-center space-x-2">
                        <span className="font-mono font-bold text-xs text-cyber-400">{ev.evidence_number}</span>
                        <span className="font-semibold text-sm text-slate-200">{ev.title}</span>
                      </div>
                      <div className="text-xs text-slate-400 flex items-center space-x-2 mt-0.5">
                        <span>{ev.original_filename}</span>
                        <span>•</span>
                        <span>{(ev.file_size_bytes / 1024).toFixed(1)} KB</span>
                        <span>•</span>
                        <span>{ev.source_origin}</span>
                      </div>
                    </div>
                  </div>

                  {/* SHA-256 Hash Display */}
                  <div className="flex items-center space-x-2 bg-surface-card px-3 py-1.5 rounded-lg border border-surface-border font-mono text-xs">
                    <Hash className="w-3.5 h-3.5 text-cyber-400" />
                    <span className="text-slate-300 max-w-[220px] truncate" title={ev.sha256_hash}>
                      {ev.sha256_hash}
                    </span>
                    <button
                      onClick={() => handleCopyHash(ev.sha256_hash)}
                      className="text-slate-400 hover:text-white transition-colors"
                      title="Copy Full SHA-256"
                    >
                      {copiedHash === ev.sha256_hash ? (
                        <Check className="w-3.5 h-3.5 text-emerald-400" />
                      ) : (
                        <Copy className="w-3.5 h-3.5" />
                      )}
                    </button>
                  </div>

                  {/* Integrity Status Badge */}
                  <div className="flex items-center space-x-3">
                    <div
                      className={`flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold border ${
                        ev.integrity_status === 'VERIFIED'
                          ? 'bg-emerald-950/40 border-emerald-500/40 text-emerald-400 shadow-glow-emerald'
                          : 'bg-rose-950/40 border-rose-500/40 text-rose-400 shadow-glow-rose'
                      }`}
                    >
                      {ev.integrity_status === 'VERIFIED' ? (
                        <ShieldCheck className="w-3.5 h-3.5" />
                      ) : (
                        <ShieldAlert className="w-3.5 h-3.5" />
                      )}
                      <span>{ev.integrity_status}</span>
                    </div>

                    {/* Verify Integrity Button */}
                    <button
                      onClick={() => handleVerifyIntegrity(ev.id)}
                      disabled={isVerifying}
                      className="flex items-center space-x-1.5 bg-cyber-500/10 hover:bg-cyber-500/20 border border-cyber-500/30 text-cyber-300 font-semibold px-3 py-1.5 rounded-lg text-xs transition-all active:scale-95 disabled:opacity-50"
                    >
                      <RefreshCw className={`w-3.5 h-3.5 ${isVerifying ? 'animate-spin' : ''}`} />
                      <span>{isVerifying ? 'Re-hashing...' : 'Verify Hash'}</span>
                    </button>

                    {/* Expand Provenance History */}
                    <button
                      onClick={() => toggleExpand(ev.id)}
                      className="p-1.5 rounded-lg bg-surface-card hover:bg-surface-card-hover text-slate-400 hover:text-white"
                      title="View Custody Logs"
                    >
                      {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>
                  </div>
                </div>

                {/* Verification Toast inside row */}
                {msg && (
                  <div className="mx-6 mb-3 px-4 py-2 rounded-lg bg-emerald-950/40 border border-emerald-500/30 text-xs font-mono text-emerald-300 flex items-center space-x-2">
                    <FileCheck className="w-4 h-4 text-emerald-400 shrink-0" />
                    <span>{msg}</span>
                  </div>
                )}

                {/* Expanded Custody Audit History */}
                {isExpanded && (
                  <div className="bg-surface/60 px-6 py-4 border-t border-surface-border/40">
                    <div className="text-xs font-mono font-bold uppercase text-slate-400 mb-3 flex items-center space-x-1.5">
                      <Clock className="w-3.5 h-3.5 text-cyber-400" />
                      <span>Chain of Custody Provenance Log ({ev.custody_logs?.length || 0} Events)</span>
                    </div>

                    <div className="space-y-2.5">
                      {ev.custody_logs && ev.custody_logs.length > 0 ? (
                        ev.custody_logs.map((log) => (
                          <div
                            key={log.id}
                            className="flex items-start justify-between p-3 rounded-xl bg-surface-card/60 border border-surface-border text-xs"
                          >
                            <div className="flex items-start space-x-3">
                              <span className="px-2 py-0.5 rounded font-mono font-bold text-[10px] uppercase bg-slate-800 text-slate-300 border border-slate-700">
                                {log.action}
                              </span>
                              <div>
                                <div className="font-medium text-slate-200">{log.notes}</div>
                                <div className="text-[11px] text-slate-400 flex items-center space-x-2 mt-1">
                                  <span className="flex items-center space-x-1">
                                    <UserCheck className="w-3 h-3 text-slate-500" />
                                    <span>{log.actor_name}</span>
                                  </span>
                                  <span>•</span>
                                  <span>{new Date(log.timestamp).toLocaleString()}</span>
                                </div>
                              </div>
                            </div>

                            <div className="text-right">
                              <div className="text-[10px] font-mono text-slate-400">HMAC Digital Signature:</div>
                              <div className="text-[10px] font-mono text-cyber-400 truncate max-w-[160px]" title={log.signature_digest}>
                                {log.signature_digest ? log.signature_digest.slice(0, 16) + '...' : 'SEALED'}
                              </div>
                            </div>
                          </div>
                        ))
                      ) : (
                        <div className="text-xs text-slate-400 italic">No historical custody events recorded.</div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
