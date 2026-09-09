import React from 'react';
import {
  ShieldCheck,
  Cpu,
  Clock,
  Key,
  Layers,
  HelpCircle,
  FileCode,
  X,
  Sparkles,
  BarChart3,
} from 'lucide-react';
import { ExplainabilityTelemetry } from '../../types';

interface ExplainabilityModalProps {
  telemetry: ExplainabilityTelemetry | null;
  onClose: () => void;
}

export const ExplainabilityModal: React.FC<ExplainabilityModalProps> = ({ telemetry, onClose }) => {
  if (!telemetry) return null;

  return (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="glass-panel-elevated w-full max-w-3xl rounded-2xl border border-surface-border overflow-hidden shadow-2xl flex flex-col max-h-[90vh]">
        {/* Modal Header */}
        <div className="px-6 py-4 border-b border-surface-border flex items-center justify-between bg-surface/90">
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-lg bg-cyber-500/20 border border-cyber-500/30 flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-cyber-400" />
            </div>
            <div>
              <h3 className="font-bold text-sm text-white flex items-center space-x-2">
                <span>AI Reasoning Explainability & Telemetry Audit</span>
                <span className="px-2 py-0.5 text-[10px] font-mono bg-cyber-500/20 text-cyber-400 border border-cyber-500/30 rounded font-semibold">
                  AUDITABLE
                </span>
              </h3>
              <p className="text-[11px] text-slate-400">
                Transparent cryptographic provenance, token telemetry, and confidence calibration.
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-lg bg-surface-card hover:bg-surface-card-hover text-slate-400 hover:text-white transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 space-y-6 overflow-y-auto">
          {/* Telemetry Stats Bar */}
          <div className="grid grid-cols-4 gap-3">
            <div className="bg-surface-card p-3 rounded-xl border border-surface-border text-center">
              <div className="text-[10px] font-mono text-slate-400 uppercase">Model Engine</div>
              <div className="text-xs font-mono font-bold text-cyber-400 mt-0.5 truncate" title={telemetry.model_used}>
                {telemetry.model_used}
              </div>
            </div>
            <div className="bg-surface-card p-3 rounded-xl border border-surface-border text-center">
              <div className="text-[10px] font-mono text-slate-400 uppercase">Inference Latency</div>
              <div className="text-xs font-mono font-bold text-emerald-400 mt-0.5">
                {telemetry.latency_ms} ms
              </div>
            </div>
            <div className="bg-surface-card p-3 rounded-xl border border-surface-border text-center">
              <div className="text-[10px] font-mono text-slate-400 uppercase">Token Breakdown</div>
              <div className="text-xs font-mono font-bold text-slate-200 mt-0.5">
                {telemetry.prompt_tokens}p / {telemetry.completion_tokens}c
              </div>
            </div>
            <div className="bg-surface-card p-3 rounded-xl border border-surface-border text-center">
              <div className="text-[10px] font-mono text-slate-400 uppercase">Overall Confidence</div>
              <div className="text-xs font-mono font-bold text-emerald-400 mt-0.5">
                {Math.round(telemetry.overall_confidence * 100)}%
              </div>
            </div>
          </div>

          {/* Confidence Factor Weights Breakdown */}
          <div className="space-y-3">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono flex items-center space-x-1.5">
              <BarChart3 className="w-4 h-4 text-cyber-400" />
              <span>Multi-Factor Confidence Calibration</span>
            </h4>

            <div className="space-y-2">
              {telemetry.confidence_breakdown.map((factor, idx) => (
                <div key={idx} className="bg-surface-card p-3 rounded-xl border border-surface-border space-y-1.5 text-xs">
                  <div className="flex justify-between font-medium">
                    <span className="text-slate-200">{factor.factor_name}</span>
                    <span className="font-mono text-emerald-400 font-bold">
                      {Math.round(factor.score * 100)}% (Weight: {Math.round(factor.weight * 100)}%)
                    </span>
                  </div>
                  <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                    <div
                      className="bg-gradient-to-r from-cyber-500 to-emerald-400 h-full rounded-full"
                      style={{ width: `${factor.score * 100}%` }}
                    />
                  </div>
                  <div className="text-[11px] text-slate-400">{factor.rationale}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Chain of Thought Reasoning Path */}
          <div className="space-y-2">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono flex items-center space-x-1.5">
              <Layers className="w-4 h-4 text-cyber-400" />
              <span>Chain of Thought Deduction Steps</span>
            </h4>
            <div className="bg-surface/80 p-3.5 rounded-xl border border-surface-border space-y-1.5 text-xs font-mono text-slate-300">
              {telemetry.chain_of_thought.map((step, idx) => (
                <div key={idx} className="flex items-start space-x-2">
                  <span className="text-cyber-400 font-bold">[{idx + 1}]</span>
                  <span>{step}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Alternative Hypotheses */}
          <div className="space-y-2">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono flex items-center space-x-1.5">
              <HelpCircle className="w-4 h-4 text-amber-400" />
              <span>Alternative Investigative Hypotheses</span>
            </h4>
            <div className="bg-surface/80 p-3.5 rounded-xl border border-amber-500/30 space-y-1.5 text-xs text-amber-200">
              {telemetry.alternative_possibilities.map((hypo, idx) => (
                <div key={idx} className="flex items-start space-x-2">
                  <span className="font-bold font-mono">•</span>
                  <span>{hypo}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Raw Prompt Inspectability */}
          <div className="space-y-2">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono flex items-center space-x-1.5">
              <FileCode className="w-4 h-4 text-slate-400" />
              <span>Exact Prompt Payload Dispatched</span>
            </h4>
            <pre className="text-[11px] font-mono text-slate-400 bg-black/50 p-4 rounded-xl border border-surface-border max-h-40 overflow-y-auto whitespace-pre-wrap">
              {telemetry.user_prompt_sent}
            </pre>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3 border-t border-surface-border bg-surface flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-xl bg-surface-card hover:bg-surface-card-hover border border-surface-border text-xs font-semibold text-slate-200"
          >
            Close Audit Inspector
          </button>
        </div>
      </div>
    </div>
  );
};
