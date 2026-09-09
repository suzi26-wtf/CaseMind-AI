import React, { useState, useEffect } from 'react';
import {
  Target,
  Shield,
  Bot,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Sparkles,
  Layers,
  ArrowRight,
  Zap,
  Check,
  ChevronRight,
  TrendingUp,
  HelpCircle,
  FileSearch,
  BookOpen,
  Share2,
  ExternalLink,
  Info,
} from 'lucide-react';
import { MissionControlData, Mission, Case, Evidence, InvestigationNote } from '../../types';
import { api } from '../../services/api';

interface MissionControlViewProps {
  activeCase: Case;
  evidenceList: Evidence[];
  onNavigateTab: (tabId: string) => void;
  onNoteCreated?: (note: InvestigationNote) => void;
  onUploadClick: () => void;
}

export const MissionControlView: React.FC<MissionControlViewProps> = ({
  activeCase,
  evidenceList,
  onNavigateTab,
  onNoteCreated,
  onUploadClick,
}) => {
  const [missionData, setMissionData] = useState<MissionControlData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [executingMissionId, setExecutingMissionId] = useState<string | null>(null);
  const [executedMissions, setExecutedMissions] = useState<Record<string, string>>({});

  useEffect(() => {
    loadMissionControl();
  }, [activeCase.id]);

  const loadMissionControl = async () => {
    try {
      setLoading(true);
      const data = await api.getMissionControl(activeCase.id);
      setMissionData(data);
    } catch (err) {
      console.error('Failed to load Mission Control data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleExecuteMission = async (mission: Mission) => {
    try {
      setExecutingMissionId(mission.id);
      const res = await api.executeMission(activeCase.id, mission.id);
      setExecutedMissions((prev) => ({
        ...prev,
        [mission.id]: res.execution_result,
      }));
    } catch (err) {
      console.error('Failed to execute mission:', err);
    } finally {
      setExecutingMissionId(null);
    }
  };

  if (loading && !missionData) {
    return (
      <div className="glass-panel p-12 rounded-2xl border border-surface-border text-center space-y-4 font-mono text-xs text-cyber-400">
        <div className="w-10 h-10 border-2 border-cyber-500 border-t-transparent rounded-full animate-spin mx-auto"></div>
        <div>SYNCHRONIZING MISSION CONTROL INTELLIGENCE FEED...</div>
      </div>
    );
  }

  const brief = missionData?.mission_brief || {
    summary:
      '$9.65M transferred through three shell companies. A master agreement references escrow in Zurich. An uploaded image displays localized compression tampering and conflicting payment figures.',
    mission_confidence: 74,
    primary_conflict: '$14.85M Contract Schedule vs $24.50M Wire Execution & Zurich/NY Travel Impossibility',
    key_suspects: ['Alexander Vance', 'Elena Rostova', 'Marcus Sterling'],
    primary_jurisdictions: ['Delaware, USA', 'Zurich, Switzerland', 'Grand Cayman'],
  };

  const vitals = missionData?.progress_vitals || {
    progress_percentage: 63,
    evidence_collected: evidenceList.length,
    evidence_target: 4,
    entities_count: 7,
    relationships_count: 6,
    contradictions_count: 2,
    blind_spots_count: 3,
    hypotheses_count: 2,
  };

  const missions = missionData?.active_missions || [];
  const hypotheses = missionData?.hypotheses || [];
  const blindSpots = missionData?.blind_spots || [];
  const recentLeads = missionData?.recent_leads || [];

  return (
    <div className="space-y-6">
      {/* 1. Mission Control Header & Case Command Banner */}
      <div className="glass-panel-elevated p-6 rounded-3xl border border-surface-border relative overflow-hidden bg-gradient-to-r from-slate-950 via-[#0b121e] to-slate-950 shadow-2xl">
        <div className="absolute top-0 right-0 w-96 h-96 bg-cyber-500/5 rounded-full blur-3xl pointer-events-none"></div>

        <div className="relative z-10 space-y-5">
          {/* Top Bar: Case ID + Badges */}
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-surface-border/60 pb-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 rounded-xl bg-cyber-500/20 border border-cyber-500/40 flex items-center justify-center shadow-glow">
                <Target className="w-5 h-5 text-cyber-400" />
              </div>
              <div>
                <div className="flex items-center space-x-2">
                  <span className="text-xs font-mono font-bold text-cyber-400">{activeCase.case_number}</span>
                  <span className="text-slate-600">•</span>
                  <span className="text-xs font-mono px-2 py-0.5 rounded bg-emerald-950/40 text-emerald-300 border border-emerald-500/40 font-semibold">
                    STATUS: ACTIVE INVESTIGATION
                  </span>
                  <span className="text-xs font-mono px-2 py-0.5 rounded bg-rose-950/40 text-rose-300 border border-rose-500/40 font-semibold">
                    {activeCase.security_clearance}
                  </span>
                </div>
                <h1 className="text-lg md:text-xl font-extrabold text-white tracking-tight mt-0.5">
                  {activeCase.title}
                </h1>
              </div>
            </div>

            <div className="flex items-center space-x-4 text-xs font-mono text-slate-400">
              <div>
                <span className="text-slate-500">LEAD:</span>{' '}
                <span className="text-slate-200 font-bold">Special Agent Sarah Vance</span>
              </div>
              <div>
                <span className="text-slate-500">AI DETECTIVE:</span>{' '}
                <span className="text-cyber-400 font-bold">CaseMind Reasoning Engine</span>
              </div>
            </div>
          </div>

          {/* Mission Brief Narrative & Mission Confidence Gauge */}
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 items-center">
            <div className="lg:col-span-3 space-y-2">
              <div className="text-[11px] font-mono font-bold uppercase tracking-wider text-cyber-400 flex items-center space-x-1.5">
                <Sparkles className="w-3.5 h-3.5" />
                <span>ACTIVE MISSION BRIEF & WORKING THEORY</span>
              </div>
              <p className="text-xs md:text-sm text-slate-200 leading-relaxed font-sans">
                {brief.summary}
              </p>
              <div className="flex flex-wrap items-center gap-2 pt-1">
                <span className="text-[10px] font-mono text-slate-400">CORE RED FLAG:</span>
                <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-rose-950/30 text-rose-300 border border-rose-500/30 font-semibold">
                  {brief.primary_conflict}
                </span>
              </div>
            </div>

            {/* Mission Confidence Gauge */}
            <div className="p-4 rounded-2xl bg-surface-card/70 border border-surface-border space-y-2 text-center">
              <div className="text-[10px] font-mono text-slate-400 uppercase font-bold">Mission Confidence</div>
              <div className="text-3xl font-extrabold font-mono text-cyber-400 tracking-tight">
                {brief.mission_confidence}%
              </div>
              <div className="text-[11px] text-slate-400">Multi-Vector Corroboration</div>
              <div className="w-full bg-slate-900 rounded-full h-1.5 overflow-hidden">
                <div
                  className="bg-gradient-to-r from-cyber-500 to-emerald-400 h-full rounded-full"
                  style={{ width: `${brief.mission_confidence}%` }}
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Case Progress Bar & Vital Signs */}
      <div className="glass-panel p-5 rounded-2xl border border-surface-border space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center space-x-2">
            <TrendingUp className="w-4 h-4 text-cyber-400" />
            <h3 className="text-xs font-bold text-white uppercase tracking-wider font-mono">
              Investigation Progress & Vital Signs
            </h3>
          </div>
          <span className="text-xs font-mono text-cyber-400 font-bold">
            {vitals.progress_percentage}% CASE RESOLUTION TARGET
          </span>
        </div>

        {/* Progress Bar */}
        <div className="w-full bg-surface-card rounded-full h-2.5 overflow-hidden border border-surface-border">
          <div
            className="bg-gradient-to-r from-cyber-500 via-indigo-400 to-emerald-400 h-full rounded-full transition-all duration-700"
            style={{ width: `${vitals.progress_percentage}%` }}
          />
        </div>

        {/* Vital Signs Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3 text-center">
          <button
            onClick={() => onNavigateTab('image-forensics')}
            className="p-3 rounded-xl bg-surface-card/60 hover:bg-surface-card border border-surface-border hover:border-cyber-500/40 transition-all text-left"
          >
            <div className="text-[10px] font-mono text-slate-400">EVIDENCE</div>
            <div className="text-base font-bold font-mono text-white mt-0.5">
              {vitals.evidence_collected} / {vitals.evidence_target}
            </div>
          </button>

          <button
            onClick={() => onNavigateTab('graph')}
            className="p-3 rounded-xl bg-surface-card/60 hover:bg-surface-card border border-surface-border hover:border-cyber-500/40 transition-all text-left"
          >
            <div className="text-[10px] font-mono text-slate-400">ENTITIES</div>
            <div className="text-base font-bold font-mono text-cyber-300 mt-0.5">{vitals.entities_count}</div>
          </button>

          <button
            onClick={() => onNavigateTab('graph')}
            className="p-3 rounded-xl bg-surface-card/60 hover:bg-surface-card border border-surface-border hover:border-cyber-500/40 transition-all text-left"
          >
            <div className="text-[10px] font-mono text-slate-400">RELATIONSHIPS</div>
            <div className="text-base font-bold font-mono text-indigo-300 mt-0.5">{vitals.relationships_count}</div>
          </button>

          <button
            onClick={() => onNavigateTab('timeline')}
            className="p-3 rounded-xl bg-surface-card/60 hover:bg-surface-card border border-surface-border hover:border-cyber-500/40 transition-all text-left"
          >
            <div className="text-[10px] font-mono text-slate-400">CONTRADICTIONS</div>
            <div className="text-base font-bold font-mono text-rose-400 mt-0.5">{vitals.contradictions_count}</div>
          </button>

          <button
            onClick={() => onNavigateTab('notebook')}
            className="p-3 rounded-xl bg-surface-card/60 hover:bg-surface-card border border-surface-border hover:border-cyber-500/40 transition-all text-left"
          >
            <div className="text-[10px] font-mono text-slate-400">BLIND SPOTS</div>
            <div className="text-base font-bold font-mono text-amber-400 mt-0.5">{vitals.blind_spots_count}</div>
          </button>

          <button
            onClick={() => onNavigateTab('notebook')}
            className="p-3 rounded-xl bg-surface-card/60 hover:bg-surface-card border border-surface-border hover:border-cyber-500/40 transition-all text-left"
          >
            <div className="text-[10px] font-mono text-slate-400">HYPOTHESES</div>
            <div className="text-base font-bold font-mono text-emerald-400 mt-0.5">{vitals.hypotheses_count}</div>
          </button>
        </div>
      </div>

      {/* 3. Main Split: Active Missions (Action Cards) & AI Detective Insights */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: ⭐ Prioritized Active Missions */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Zap className="w-4 h-4 text-amber-400" />
              <h3 className="text-sm font-bold text-white uppercase tracking-wider font-mono">
                Active Missions & Prioritized Next Actions
              </h3>
            </div>
            <span className="text-[11px] font-mono text-slate-400">AI-Ranked Priority</span>
          </div>

          <div className="space-y-3">
            {missions.map((mission) => {
              const isExecuted = !!executedMissions[mission.id];
              const isRunning = executingMissionId === mission.id;

              return (
                <div
                  key={mission.id}
                  className={`glass-panel p-5 rounded-2xl border transition-all space-y-3 ${
                    isExecuted
                      ? 'bg-emerald-950/20 border-emerald-500/40'
                      : 'border-surface-border hover:border-cyber-500/40 bg-surface-card/40'
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="space-y-1">
                      <div className="flex items-center space-x-2">
                        {/* Star Rating */}
                        <div className="flex text-amber-400 text-xs font-mono font-bold tracking-tighter">
                          {'★'.repeat(mission.stars)}
                          {'☆'.repeat(5 - mission.stars)}
                        </div>
                        <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-surface-card border border-surface-border text-slate-300 font-semibold">
                          IMPACT: {mission.estimated_impact.toUpperCase()}
                        </span>
                        <span className="text-[10px] font-mono text-slate-500">
                          {mission.estimated_time}
                        </span>
                      </div>

                      <h4 className="text-sm font-bold text-white mt-1">{mission.title}</h4>
                      <p className="text-xs text-slate-300 leading-relaxed">{mission.description}</p>
                    </div>

                    {/* Action Button */}
                    <button
                      onClick={() => handleExecuteMission(mission)}
                      disabled={isRunning || isExecuted}
                      className={`px-3.5 py-2 rounded-xl text-xs font-bold font-mono flex items-center space-x-1.5 shrink-0 transition-all ${
                        isExecuted
                          ? 'bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 cursor-default'
                          : 'bg-cyber-500 hover:bg-cyber-400 text-slate-950 shadow-glow active:scale-95'
                      }`}
                    >
                      {isRunning ? (
                        <>
                          <div className="w-3 h-3 border-2 border-slate-950 border-t-transparent rounded-full animate-spin" />
                          <span>Running...</span>
                        </>
                      ) : isExecuted ? (
                        <>
                          <Check className="w-3.5 h-3.5 text-emerald-400" />
                          <span>Executed ✓</span>
                        </>
                      ) : (
                        <>
                          <Zap className="w-3.5 h-3.5" />
                          <span>Execute Mission</span>
                        </>
                      )}
                    </button>
                  </div>

                  {/* Rationale Bar */}
                  <div className="pt-2 border-t border-surface-border/50 text-[11px] text-slate-400 flex items-start space-x-1.5">
                    <Info className="w-3.5 h-3.5 text-cyber-400 shrink-0 mt-0.5" />
                    <span><b>Detective Rationale:</b> {mission.rationale}</span>
                  </div>

                  {/* Execution Feedback Note */}
                  {isExecuted && (
                    <div className="p-2.5 rounded-lg bg-emerald-950/40 border border-emerald-500/30 text-[11px] text-emerald-300 flex items-center justify-between font-mono">
                      <span>{executedMissions[mission.id]}</span>
                      <button
                        onClick={() => onNavigateTab('notebook')}
                        className="underline hover:text-white"
                      >
                        View in Notebook &rarr;
                      </button>
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {/* Cross-Evidence Dot Connector */}
          <div className="glass-panel p-5 rounded-2xl border border-surface-border space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono flex items-center space-x-2">
                <Share2 className="w-4 h-4 text-indigo-400" />
                <span>Cross-Evidence Connection Thread</span>
              </h4>
              <button
                onClick={() => onNavigateTab('graph')}
                className="text-xs text-cyber-400 hover:text-white font-mono flex items-center space-x-1"
              >
                <span>Open Investigation Wall</span>
                <ChevronRight className="w-3 h-3" />
              </button>
            </div>

            <div className="p-4 rounded-xl bg-surface-card/60 border border-surface-border space-y-3 text-xs">
              <div className="flex flex-wrap items-center gap-2 font-mono">
                <span className="px-2.5 py-1 rounded-lg bg-rose-950/40 border border-rose-500/40 text-rose-300 font-bold">
                  [EVD-001] Wire Receipt
                </span>
                <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                <span className="text-rose-400 font-bold text-[11px]">$9.65M Contradiction</span>
                <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                <span className="px-2.5 py-1 rounded-lg bg-indigo-950/40 border border-indigo-500/40 text-indigo-300 font-bold">
                  [EVD-002] Settlement PDF
                </span>
                <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                <span className="px-2.5 py-1 rounded-lg bg-emerald-950/40 border border-emerald-500/40 text-emerald-300 font-bold">
                  Helios Bank (Zurich)
                </span>
                <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                <span className="px-2.5 py-1 rounded-lg bg-purple-950/40 border border-purple-500/40 text-purple-300 font-bold">
                  Alexander Vance
                </span>
              </div>
              <p className="text-[11px] text-slate-300 leading-relaxed">
                The banking receipt amount is refuted by the initial contractual liability in Exhibit 2.
                Funds were diverted to Cayman conduit account with secondary conversion to crypto cold storage within 48h.
              </p>
            </div>
          </div>
        </div>

        {/* Right Col: AI Hypothesis Engine & Detective Leads */}
        <div className="space-y-5">
          {/* AI Hypothesis Engine */}
          <div className="glass-panel-elevated p-5 rounded-2xl border border-surface-border space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <Sparkles className="w-4 h-4 text-cyber-400" />
                <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono">
                  AI Hypothesis Engine
                </h4>
              </div>
              <span className="text-[10px] font-mono text-slate-400">Probabilistic Modeling</span>
            </div>

            <div className="space-y-3">
              {hypotheses.map((hyp) => (
                <div
                  key={hyp.id}
                  className={`p-4 rounded-xl border space-y-2 text-xs ${
                    hyp.status === 'LEADING'
                      ? 'bg-cyber-950/20 border-cyber-500/40 shadow-glow'
                      : 'bg-surface-card border-surface-border'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-white text-xs">{hyp.title}</span>
                    <span
                      className={`font-mono text-xs font-extrabold px-2 py-0.5 rounded ${
                        hyp.probability_percent > 50
                          ? 'bg-cyber-500/20 text-cyber-300 border border-cyber-500/40'
                          : 'bg-slate-800 text-slate-400'
                      }`}
                    >
                      {hyp.probability_percent}% PROBABILITY
                    </span>
                  </div>

                  <p className="text-[11px] text-slate-300 leading-relaxed">{hyp.description}</p>

                  <div className="space-y-1 text-[11px] text-slate-400 pt-1 border-t border-surface-border/50">
                    <div className="font-mono text-[10px] text-slate-500 uppercase">Primary Corroborating Vectors:</div>
                    {hyp.primary_arguments.map((arg, idx) => (
                      <div key={idx} className="flex items-start space-x-1.5">
                        <span className="text-cyber-400">•</span>
                        <span>{arg}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Proactive Detective Leads */}
          <div className="glass-panel p-5 rounded-2xl border border-surface-border space-y-3">
            <div className="flex items-center space-x-2">
              <Bot className="w-4 h-4 text-cyber-400" />
              <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono">
                Recent Detective Leads
              </h4>
            </div>

            <div className="space-y-2.5">
              {recentLeads.map((lead) => (
                <div key={lead.id} className="p-3 rounded-xl bg-surface-card border border-surface-border space-y-1 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-rose-300">{lead.title}</span>
                    <span className="text-[10px] font-mono text-slate-500">
                      {new Date(lead.discovered_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-300 leading-relaxed">{lead.description}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Missing Evidence & Blind Spots */}
          <div className="glass-panel p-5 rounded-2xl border border-surface-border space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <AlertTriangle className="w-4 h-4 text-amber-400" />
                <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono">
                  Missing Evidence & Blind Spots
                </h4>
              </div>
              <span className="text-[10px] font-mono text-amber-400 font-bold">{blindSpots.length} GAPS</span>
            </div>

            <div className="space-y-2">
              {blindSpots.map((spot) => (
                <div key={spot.id} className="p-3 rounded-xl bg-surface-card border border-surface-border space-y-1 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-white">{spot.title}</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-amber-950/40 text-amber-300 border border-amber-500/30">
                      {spot.risk_level} RISK
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400">{spot.description}</p>
                  <div className="text-[10px] text-cyber-400 font-mono mt-1">
                    <b>Remedy:</b> {spot.recommended_acquisition}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
