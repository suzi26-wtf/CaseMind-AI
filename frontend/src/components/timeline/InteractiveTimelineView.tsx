import React, { useState, useEffect } from 'react';
import {
  Clock,
  AlertTriangle,
  CreditCard,
  MessageSquare,
  FileCheck,
  Camera,
  MapPin,
  Filter,
  PlusCircle,
  Calendar,
  CheckCircle,
} from 'lucide-react';
import { TimelineSummary, TimelineEvent } from '../../types';
import { api } from '../../services/api';

interface InteractiveTimelineViewProps {
  caseId: string;
}

export const InteractiveTimelineView: React.FC<InteractiveTimelineViewProps> = ({ caseId }) => {
  const [summary, setSummary] = useState<TimelineSummary | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [categoryFilter, setCategoryFilter] = useState<string>('ALL');
  const [conflictsOnly, setConflictsOnly] = useState<boolean>(false);

  useEffect(() => {
    loadTimeline();
  }, [caseId, categoryFilter, conflictsOnly]);

  const loadTimeline = async () => {
    try {
      setLoading(true);
      const cat = categoryFilter === 'ALL' ? undefined : categoryFilter;
      const data = await api.getTimeline(caseId, cat, conflictsOnly);
      setSummary(data);
    } catch (err) {
      console.error('Failed to load timeline:', err);
    } finally {
      setLoading(false);
    }
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'TRANSACTION':
        return <CreditCard className="w-4 h-4 text-emerald-400" />;
      case 'COMMUNICATION':
        return <MessageSquare className="w-4 h-4 text-cyan-400" />;
      case 'MEDIA_CREATION':
        return <Camera className="w-4 h-4 text-amber-400" />;
      case 'FILING':
      default:
        return <FileCheck className="w-4 h-4 text-indigo-400" />;
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner & Metric Summary */}
      <div className="glass-panel p-5 rounded-2xl border border-surface-border flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded-xl bg-cyber-500/20 border border-cyber-500/30 flex items-center justify-center">
            <Clock className="w-5 h-5 text-cyber-400" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white flex items-center space-x-2">
              <span>Chronological Event Sequencer & Conflict Matrix</span>
              {summary && summary.conflict_count > 0 && (
                <span className="px-2 py-0.5 text-[10px] font-mono bg-rose-500/20 text-rose-400 border border-rose-500/30 rounded-full font-bold flex items-center space-x-1">
                  <AlertTriangle className="w-3 h-3" />
                  <span>{summary.conflict_count} TEMPORAL CONFLICTS DETECTED</span>
                </span>
              )}
            </h3>
            <p className="text-[11px] text-slate-400">
              Chronologically ordered event sequence from EXIF timestamps, wire disbursements, contracts, and witness logs.
            </p>
          </div>
        </div>

        {/* Filters */}
        <div className="flex items-center space-x-3 text-xs">
          <div className="flex items-center space-x-1 bg-surface-card border border-surface-border p-1 rounded-xl">
            {['ALL', 'TRANSACTION', 'COMMUNICATION', 'FILING', 'MEDIA_CREATION'].map((cat) => (
              <button
                key={cat}
                onClick={() => setCategoryFilter(cat)}
                className={`px-2.5 py-1 rounded-lg font-medium transition-all ${
                  categoryFilter === cat
                    ? 'bg-cyber-500 text-slate-950 font-bold'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {cat.replace('_', ' ')}
              </button>
            ))}
          </div>

          <button
            onClick={() => setConflictsOnly(!conflictsOnly)}
            className={`px-3 py-1.5 rounded-xl border text-xs font-mono font-bold transition-all flex items-center space-x-1.5 ${
              conflictsOnly
                ? 'bg-rose-950/60 border-rose-500 text-rose-300 shadow-glow-rose'
                : 'bg-surface-card border-surface-border text-slate-400 hover:text-white'
            }`}
          >
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Conflicts Only</span>
          </button>
        </div>
      </div>

      {/* Timeline Stream */}
      <div className="relative pl-6 space-y-6 before:absolute before:left-3 before:top-3 before:bottom-3 before:w-0.5 before:bg-surface-border">
        {summary?.events && summary.events.length > 0 ? (
          summary.events.map((ev, index) => {
            const dateStr = new Date(ev.event_timestamp).toLocaleString('en-US', {
              month: 'short',
              day: 'numeric',
              year: 'numeric',
              hour: '2-digit',
              minute: '2-digit',
              timeZoneName: 'short',
            });

            return (
              <div key={ev.id} className="relative group">
                {/* Node marker */}
                <div
                  className={`absolute -left-6 top-1.5 w-6 h-6 rounded-full border flex items-center justify-center transition-all ${
                    ev.is_conflicting
                      ? 'bg-rose-950 border-rose-500 text-rose-400 shadow-glow-rose'
                      : 'bg-surface-card border-cyber-500/40 text-cyber-400'
                  }`}
                >
                  {getCategoryIcon(ev.category)}
                </div>

                {/* Event Card */}
                <div
                  className={`glass-panel p-5 rounded-2xl border transition-all ${
                    ev.is_conflicting
                      ? 'border-rose-500/50 bg-rose-950/15 shadow-glow-rose'
                      : 'border-surface-border hover:border-cyber-500/40'
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex items-center space-x-2 text-xs font-mono">
                        <span className="text-cyber-400 font-bold">{dateStr}</span>
                        <span className="text-slate-500">•</span>
                        <span className="text-slate-400 uppercase font-semibold">{ev.category}</span>
                        {ev.source_label && (
                          <>
                            <span className="text-slate-500">•</span>
                            <span className="text-slate-400">Source: {ev.source_label}</span>
                          </>
                        )}
                      </div>
                      <h4 className="text-base font-bold text-white mt-1">{ev.title}</h4>
                      <p className="text-xs text-slate-300 mt-1 leading-relaxed">{ev.description}</p>
                    </div>

                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-surface-card text-slate-400 border border-surface-border">
                      {Math.round(ev.confidence_score * 100)}% CONFIDENCE
                    </span>
                  </div>

                  {/* Location & Actors */}
                  <div className="flex flex-wrap items-center gap-3 mt-3 pt-3 border-t border-surface-border/40 text-xs">
                    {ev.location && (
                      <span className="flex items-center space-x-1 text-slate-300 font-mono text-[11px]">
                        <MapPin className="w-3.5 h-3.5 text-cyber-400" />
                        <span>{ev.location}</span>
                      </span>
                    )}

                    {ev.actor_names && ev.actor_names.length > 0 && (
                      <div className="flex items-center space-x-1">
                        <span className="text-slate-500 text-[11px]">Actors:</span>
                        {ev.actor_names.map((name) => (
                          <span
                            key={name}
                            className="text-[11px] font-semibold bg-surface-card px-2 py-0.5 rounded text-slate-200 border border-surface-border"
                          >
                            {name}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Temporal Conflict Alert Box */}
                  {ev.is_conflicting && ev.conflict_details && (
                    <div className="mt-3 p-3 rounded-xl bg-rose-950/40 border border-rose-500/50 text-xs text-rose-300 flex items-start space-x-2">
                      <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                      <div>
                        <span className="font-bold font-mono uppercase">TEMPORAL IMPOSSIBILITY ALERT: </span>
                        <span>{ev.conflict_details}</span>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            );
          })
        ) : (
          <div className="glass-panel p-10 rounded-2xl border border-surface-border text-center text-xs text-slate-400">
            No chronological timeline events match the active filter criteria.
          </div>
        )}
      </div>
    </div>
  );
};
