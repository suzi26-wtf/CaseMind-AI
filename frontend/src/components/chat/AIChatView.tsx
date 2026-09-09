import React, { useState, useEffect, useRef } from 'react';
import {
  Bot,
  User,
  Send,
  Sparkles,
  Layers,
  ShieldCheck,
  HelpCircle,
  Clock,
  Cpu,
  ChevronDown,
  ChevronUp,
  FileSearch,
  PlusCircle,
  Check,
  Camera,
  Search,
  BookOpen,
  Sliders,
} from 'lucide-react';
import { ChatMessage, ExplainabilityTelemetry, Evidence, InvestigationNote } from '../../types';
import { api } from '../../services/api';
import { ExplainabilityModal } from '../explainability/ExplainabilityModal';

interface AIChatViewProps {
  caseId: string;
  evidenceList: Evidence[];
  onNavigateTab?: (tabId: string) => void;
  onNoteCreated?: (note: InvestigationNote) => void;
}

export const AIChatView: React.FC<AIChatViewProps> = ({
  caseId,
  evidenceList,
  onNavigateTab,
  onNoteCreated,
}) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputQuery, setInputQuery] = useState<string>('');
  const [sending, setSending] = useState<boolean>(false);
  const [selectedTelemetry, setSelectedTelemetry] = useState<ExplainabilityTelemetry | null>(null);
  const [expandedReasoning, setExpandedReasoning] = useState<Record<string, boolean>>({});
  const [pinnedMsgIds, setPinnedMsgIds] = useState<Record<string, boolean>>({});
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadChatHistory();
  }, [caseId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const loadChatHistory = async () => {
    try {
      const history = await api.getChatHistory(caseId);
      setMessages(history);
    } catch (err) {
      console.error('Failed to load chat history:', err);
    }
  };

  const handleSendMessage = async (queryText?: string) => {
    const textToSend = queryText || inputQuery;
    if (!textToSend.trim() || sending) return;

    setInputQuery('');
    setSending(true);

    const tempUserMsg: ChatMessage = {
      id: `temp-${Date.now()}`,
      case_id: caseId,
      sender: 'USER',
      content: textToSend,
      reasoning_steps: [],
      cited_evidence_ids: [],
      confidence_score: 1.0,
      alternative_hypotheses: [],
      model_name: 'user',
      token_count: Math.floor(textToSend.length / 4),
      latency_ms: 0,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);

    try {
      const assistantMsg = await api.sendChatMessage(caseId, textToSend);
      setMessages((prev) => [...prev.filter((m) => m.id !== tempUserMsg.id), tempUserMsg, assistantMsg]);
    } catch (err) {
      console.error('Chat error:', err);
    } finally {
      setSending(false);
    }
  };

  const handleOpenTelemetry = async (messageId: string) => {
    try {
      const tel = await api.getExplainability(messageId);
      setSelectedTelemetry(tel);
    } catch (err) {
      console.error('Failed to fetch telemetry:', err);
    }
  };

  const handlePinAssistantMessage = async (msg: ChatMessage) => {
    try {
      const note = await api.createNote({
        case_id: caseId,
        title: `AI Copilot Finding: ${msg.content.slice(0, 50).replace(/[#*]/g, '')}...`,
        content: msg.content,
        tags: ['AI_COPILOT', 'REASONING_EVIDENCE', 'SWGDE_EVALUATION'],
        source_type: 'AI_COPILOT_PIN',
        is_pinned: false,
        linked_algorithms: ['GEMINI_REASONER', 'CHAIN_OF_THOUGHT'],
      });
      setPinnedMsgIds((prev) => ({ ...prev, [msg.id]: true }));
      if (onNoteCreated) onNoteCreated(note);
      setTimeout(() => {
        setPinnedMsgIds((prev) => ({ ...prev, [msg.id]: false }));
      }, 3000);
    } catch (err) {
      console.error('Failed to pin note:', err);
    }
  };

  const toggleReasoning = (id: string) => {
    setExpandedReasoning((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  // Helper to render inline clickable traceable tags
  const renderMessageContent = (content: string) => {
    // Regex for badges like [ELA], [NOISE], [CLONE], [EXIF], [OCR], [CUSTODY], [EVD-...]
    const parts = content.split(/(\[ELA\]|\[NOISE\]|\[CLONE\]|\[EXIF\]|\[OCR\]|\[CUSTODY\]|\[EVD-[a-zA-Z0-9-]+\])/g);

    return (
      <div className="whitespace-pre-wrap font-sans leading-relaxed">
        {parts.map((part, index) => {
          if (part === '[ELA]') {
            return (
              <button
                key={index}
                onClick={() => onNavigateTab && onNavigateTab('image-forensics')}
                className="inline-flex items-center space-x-1 px-1.5 py-0.5 mx-0.5 rounded bg-rose-500/20 text-rose-300 hover:bg-rose-500/30 border border-rose-500/40 text-[10px] font-mono font-bold transition-colors cursor-pointer"
                title="Open Error Level Analysis (ELA) Inspector"
              >
                <Layers className="w-3 h-3 text-rose-400" />
                <span>ELA</span>
              </button>
            );
          }
          if (part === '[NOISE]') {
            return (
              <button
                key={index}
                onClick={() => onNavigateTab && onNavigateTab('image-forensics')}
                className="inline-flex items-center space-x-1 px-1.5 py-0.5 mx-0.5 rounded bg-cyan-500/20 text-cyan-300 hover:bg-cyan-500/30 border border-cyan-500/40 text-[10px] font-mono font-bold transition-colors cursor-pointer"
                title="Open Sensor Noise Residual Inspector"
              >
                <Sliders className="w-3 h-3 text-cyan-400" />
                <span>NOISE</span>
              </button>
            );
          }
          if (part === '[CLONE]') {
            return (
              <button
                key={index}
                onClick={() => onNavigateTab && onNavigateTab('image-forensics')}
                className="inline-flex items-center space-x-1 px-1.5 py-0.5 mx-0.5 rounded bg-amber-500/20 text-amber-300 hover:bg-amber-500/30 border border-amber-500/40 text-[10px] font-mono font-bold transition-colors cursor-pointer"
                title="Open Copy-Move / Clone Detector"
              >
                <Layers className="w-3 h-3 text-amber-400" />
                <span>CLONE</span>
              </button>
            );
          }
          if (part === '[EXIF]') {
            return (
              <button
                key={index}
                onClick={() => onNavigateTab && onNavigateTab('image-forensics')}
                className="inline-flex items-center space-x-1 px-1.5 py-0.5 mx-0.5 rounded bg-purple-500/20 text-purple-300 hover:bg-purple-500/30 border border-purple-500/40 text-[10px] font-mono font-bold transition-colors cursor-pointer"
                title="Inspect EXIF Metadata"
              >
                <Camera className="w-3 h-3 text-purple-400" />
                <span>EXIF</span>
              </button>
            );
          }
          if (part === '[OCR]') {
            return (
              <button
                key={index}
                onClick={() => onNavigateTab && onNavigateTab('doc-intelligence')}
                className="inline-flex items-center space-x-1 px-1.5 py-0.5 mx-0.5 rounded bg-indigo-500/20 text-indigo-300 hover:bg-indigo-500/30 border border-indigo-500/40 text-[10px] font-mono font-bold transition-colors cursor-pointer"
                title="Inspect Document Clauses & OCR"
              >
                <FileSearch className="w-3 h-3 text-indigo-400" />
                <span>OCR</span>
              </button>
            );
          }
          if (part === '[CUSTODY]') {
            return (
              <button
                key={index}
                onClick={() => onNavigateTab && onNavigateTab('custody')}
                className="inline-flex items-center space-x-1 px-1.5 py-0.5 mx-0.5 rounded bg-emerald-500/20 text-emerald-300 hover:bg-emerald-500/30 border border-emerald-500/40 text-[10px] font-mono font-bold transition-colors cursor-pointer"
                title="Inspect Chain of Custody & Hash Audit Ledger"
              >
                <ShieldCheck className="w-3 h-3 text-emerald-400" />
                <span>CUSTODY</span>
              </button>
            );
          }
          if (part.startsWith('[EVD-')) {
            return (
              <span
                key={index}
                className="inline-block px-1.5 py-0.5 mx-0.5 rounded bg-cyber-500/20 text-cyber-300 border border-cyber-500/40 text-[10px] font-mono font-bold"
              >
                {part}
              </span>
            );
          }
          return <span key={index}>{part}</span>;
        })}
      </div>
    );
  };

  const samplePrompts = [
    'Evaluate image evidence for localized JPEG recompression or clone stamp anomalies.',
    'Examine wire transfer disbursements for cross-document monetary contradictions.',
    'Trace suspect Alexander Vance centrality in the illicit corporate network.',
    'Review timeline chronology and flag any impossible travel indicators.',
  ];

  return (
    <div className="flex flex-col h-[calc(100vh-8.5rem)] space-y-4">
      {/* Top Copilot Header */}
      <div className="glass-panel p-4 rounded-2xl border border-surface-border flex items-center justify-between shrink-0">
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 rounded-lg bg-cyber-500/20 border border-cyber-500/30 flex items-center justify-center shadow-glow">
            <Bot className="w-4 h-4 text-cyber-400" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white flex items-center space-x-2">
              <span>CaseMind AI Forensic Copilot</span>
              <span className="px-2 py-0.5 text-[10px] font-mono bg-cyber-500/20 text-cyber-400 border border-cyber-500/30 rounded font-semibold">
                SWGDE / ISO-27037 CALIBRATED
              </span>
            </h3>
            <p className="text-[11px] text-slate-400">
              Evidence-traceable reasoning citing observable forensic vectors and uncertainty limits.
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-3 text-xs font-mono text-slate-400">
          <span className="flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse-slow"></span>
            <span>CONTEXT: {evidenceList.length} ARTIFACTS</span>
          </span>
          {onNavigateTab && (
            <button
              onClick={() => onNavigateTab('notebook')}
              className="flex items-center space-x-1 text-cyber-400 hover:text-white px-2.5 py-1 rounded-lg bg-surface-card border border-surface-border transition-colors"
            >
              <BookOpen className="w-3.5 h-3.5" />
              <span>Notebook</span>
            </button>
          )}
        </div>
      </div>

      {/* Chat Messages Stream */}
      <div className="flex-1 glass-panel rounded-2xl border border-surface-border p-6 overflow-y-auto space-y-6">
        {messages.map((msg) => {
          const isAssistant = msg.sender === 'ASSISTANT';
          const isReasoningOpen = expandedReasoning[msg.id];
          const isPinned = pinnedMsgIds[msg.id];

          return (
            <div key={msg.id} className={`flex space-x-3.5 ${isAssistant ? 'items-start' : 'items-start justify-end'}`}>
              {isAssistant && (
                <div className="w-8 h-8 rounded-lg bg-cyber-500/20 border border-cyber-500/30 flex items-center justify-center shrink-0 mt-0.5">
                  <Bot className="w-4 h-4 text-cyber-400" />
                </div>
              )}

              <div className={`max-w-2xl space-y-3 ${isAssistant ? 'w-full' : ''}`}>
                {/* Message Bubble */}
                <div
                  className={`p-4 rounded-2xl border text-xs leading-relaxed ${
                    isAssistant
                      ? 'bg-surface-card border-surface-border text-slate-200'
                      : 'bg-cyber-600/20 border-cyber-500/40 text-cyber-100 ml-auto'
                  }`}
                >
                  {renderMessageContent(msg.content)}

                  {/* Assistant Footer Telemetry Action Bar */}
                  {isAssistant && (
                    <div className="mt-3 pt-3 border-t border-surface-border/60 flex items-center justify-between text-[11px]">
                      <div className="flex items-center space-x-2 font-mono text-slate-400">
                        <span className="text-amber-400 font-bold">
                          {Math.round(msg.confidence_score * 100)}% CONFIDENCE
                        </span>
                        <span>•</span>
                        <span>{msg.latency_ms}ms</span>
                        <span>•</span>
                        <span>{msg.token_count} tokens</span>
                      </div>

                      <div className="flex items-center space-x-2">
                        <button
                          onClick={() => handlePinAssistantMessage(msg)}
                          className={`px-2 py-1 rounded-lg border text-xs font-mono flex items-center space-x-1 transition-colors ${
                            isPinned
                              ? 'bg-emerald-950/40 border-emerald-500/50 text-emerald-300'
                              : 'bg-surface hover:bg-surface-card-hover border-surface-border text-slate-300 hover:text-white'
                          }`}
                          title="Save this analysis to the Case Investigation Notebook"
                        >
                          {isPinned ? <Check className="w-3 h-3 text-emerald-400" /> : <PlusCircle className="w-3 h-3 text-cyber-400" />}
                          <span>{isPinned ? 'Pinned!' : 'Add to Notes'}</span>
                        </button>

                        {msg.reasoning_steps && msg.reasoning_steps.length > 0 && (
                          <button
                            onClick={() => toggleReasoning(msg.id)}
                            className="text-slate-400 hover:text-white flex items-center space-x-1 font-mono transition-colors"
                          >
                            <Layers className="w-3 h-3 text-cyber-400" />
                            <span>Chain of Thought</span>
                            {isReasoningOpen ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                          </button>
                        )}

                        <button
                          onClick={() => handleOpenTelemetry(msg.id)}
                          className="px-2.5 py-1 rounded-lg bg-cyber-500/15 hover:bg-cyber-500/25 border border-cyber-500/30 text-cyber-300 font-semibold font-mono flex items-center space-x-1 transition-all"
                        >
                          <Sparkles className="w-3 h-3 text-cyber-400" />
                          <span>Audit Telemetry</span>
                        </button>
                      </div>
                    </div>
                  )}
                </div>

                {/* Collapsible Reasoning Steps */}
                {isAssistant && isReasoningOpen && msg.reasoning_steps && (
                  <div className="p-3.5 rounded-xl bg-surface/80 border border-surface-border text-xs font-mono text-slate-300 space-y-1.5 animate-fadeIn">
                    <div className="font-bold text-cyber-400 text-[10px] uppercase tracking-wider mb-1">
                      INVESTIGATIVE REASONING STEPS:
                    </div>
                    {msg.reasoning_steps.map((step, idx) => (
                      <div key={idx} className="flex items-start space-x-2 text-[11px]">
                        <span className="text-cyber-400 font-bold">[{idx + 1}]</span>
                        <span>{step}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {!isAssistant && (
                <div className="w-8 h-8 rounded-lg bg-slate-800 border border-slate-700 flex items-center justify-center shrink-0 mt-0.5">
                  <User className="w-4 h-4 text-slate-300" />
                </div>
              )}
            </div>
          );
        })}

        {sending && (
          <div className="flex items-center space-x-3 text-xs text-cyber-400 font-mono animate-pulse">
            <div className="w-8 h-8 rounded-lg bg-cyber-500/20 border border-cyber-500/30 flex items-center justify-center">
              <Bot className="w-4 h-4 text-cyber-400" />
            </div>
            <span>Evaluating cryptographic custody & performing multi-modal reasoning...</span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Prompt Chips */}
      <div className="flex items-center space-x-2 overflow-x-auto pb-1 shrink-0">
        <span className="text-[10px] font-mono text-slate-400 uppercase shrink-0">Quick Queries:</span>
        {samplePrompts.map((p, i) => (
          <button
            key={i}
            onClick={() => handleSendMessage(p)}
            className="text-[11px] px-3 py-1 rounded-lg bg-surface-card hover:bg-surface-card-hover border border-surface-border text-slate-300 hover:text-white shrink-0 font-medium transition-colors"
          >
            {p}
          </button>
        ))}
      </div>

      {/* Chat Input Bar */}
      <div className="glass-panel p-2 rounded-2xl border border-surface-border flex items-center space-x-2 shrink-0">
        <input
          type="text"
          placeholder="Query CaseMind AI regarding evidence tampering, suspects, or financial flows..."
          value={inputQuery}
          onChange={(e) => setInputQuery(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSendMessage();
            }
          }}
          className="flex-1 bg-transparent px-4 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none font-sans"
        />
        <button
          onClick={() => handleSendMessage()}
          disabled={!inputQuery.trim() || sending}
          className="bg-gradient-to-r from-cyber-600 to-cyber-500 hover:from-cyber-500 hover:to-cyber-400 text-slate-950 font-bold p-2.5 rounded-xl transition-all disabled:opacity-40 active:scale-95"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>

      {/* Explainability Telemetry Modal */}
      <ExplainabilityModal
        telemetry={selectedTelemetry}
        onClose={() => setSelectedTelemetry(null)}
      />
    </div>
  );
};
