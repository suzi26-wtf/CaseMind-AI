import React, { useState, useEffect } from 'react';
import {
  BookOpen,
  Plus,
  Pin,
  Tag,
  Trash2,
  Edit3,
  CheckCircle2,
  FileText,
  Search,
  Sparkles,
  Sliders,
  Layers,
  ShieldAlert,
} from 'lucide-react';
import { InvestigationNote } from '../../types';
import { api } from '../../services/api';

interface InvestigationNotebookViewProps {
  caseId: string;
  notes: InvestigationNote[];
  onNotesChange: (notes: InvestigationNote[]) => void;
  onNavigateTab?: (tabId: string) => void;
}

export const InvestigationNotebookView: React.FC<InvestigationNotebookViewProps> = ({
  caseId,
  notes,
  onNotesChange,
  onNavigateTab,
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTag, setSelectedTag] = useState<string>('ALL');
  const [isCreating, setIsCreating] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newContent, setNewContent] = useState('');
  const [newTags, setNewTags] = useState('HYPOTHESIS, FORENSICS');
  const [loading, setLoading] = useState(false);

  const allTags = Array.from(
    new Set(notes.flatMap((n) => n.tags || []))
  );

  const filteredNotes = notes.filter((n) => {
    const matchesSearch =
      n.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      n.content.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesTag = selectedTag === 'ALL' || n.tags.includes(selectedTag);
    return matchesSearch && matchesTag;
  });

  const handleCreateNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim() || !newContent.trim()) return;

    try {
      setLoading(true);
      const tagList = newTags
        .split(',')
        .map((t) => t.trim().toUpperCase())
        .filter((t) => t.length > 0);

      const created = await api.createNote({
        case_id: caseId,
        title: newTitle.trim(),
        content: newContent.trim(),
        tags: tagList,
        source_type: 'MANUAL_INVESTIGATOR',
        is_pinned: false,
        linked_algorithms: [],
      });

      onNotesChange([created, ...notes]);
      setNewTitle('');
      setNewContent('');
      setIsCreating(false);
    } catch (err) {
      console.error('Failed to create note:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleTogglePin = async (note: InvestigationNote) => {
    try {
      const updated = await api.updateNote(note.id, {
        is_pinned: !note.is_pinned,
      });
      onNotesChange(notes.map((n) => (n.id === note.id ? updated : n)));
    } catch (err) {
      console.error('Failed to update note pin:', err);
    }
  };

  const handleDeleteNote = async (noteId: string) => {
    try {
      await api.deleteNote(noteId);
      onNotesChange(notes.filter((n) => n.id !== noteId));
    } catch (err) {
      console.error('Failed to delete note:', err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Header & Search Bar */}
      <div className="glass-panel p-4 rounded-2xl border border-surface-border flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center space-x-3">
          <BookOpen className="w-5 h-5 text-cyber-400" />
          <div>
            <h3 className="text-sm font-bold text-white">Investigation Notebook & Hypothesis Builder</h3>
            <p className="text-[11px] text-slate-400">
              Corroborate evidence findings, maintain investigator notes, and synthesize working hypotheses for the final report.
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search notes & hypotheses..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-surface-card border border-surface-border text-xs text-white pl-8 pr-3 py-1.5 rounded-lg focus:outline-none focus:border-cyber-500 w-56 font-mono"
            />
          </div>

          <button
            onClick={() => setIsCreating(true)}
            className="flex items-center space-x-1.5 bg-cyber-500 hover:bg-cyber-400 text-slate-950 font-bold text-xs px-3 py-1.5 rounded-lg transition-all shadow-glow"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>New Note / Hypothesis</span>
          </button>
        </div>
      </div>

      {/* Tag Filter Strip */}
      {allTags.length > 0 && (
        <div className="flex items-center space-x-2 overflow-x-auto pb-1 text-xs font-mono">
          <span className="text-slate-500 text-[11px]">FILTER:</span>
          <button
            onClick={() => setSelectedTag('ALL')}
            className={`px-2.5 py-1 rounded-lg border transition-all ${
              selectedTag === 'ALL'
                ? 'bg-cyber-500/20 border-cyber-500 text-cyber-300 font-bold'
                : 'bg-surface-card border-surface-border text-slate-400 hover:text-white'
            }`}
          >
            ALL ({notes.length})
          </button>
          {allTags.map((tag) => (
            <button
              key={tag}
              onClick={() => setSelectedTag(tag)}
              className={`px-2.5 py-1 rounded-lg border transition-all ${
                selectedTag === tag
                  ? 'bg-cyber-500/20 border-cyber-500 text-cyber-300 font-bold'
                  : 'bg-surface-card border-surface-border text-slate-400 hover:text-white'
              }`}
            >
              #{tag}
            </button>
          ))}
        </div>
      )}

      {/* Creation Modal / Form */}
      {isCreating && (
        <div className="glass-panel-elevated p-5 rounded-2xl border border-cyber-500/40 space-y-4 animate-in fade-in">
          <div className="flex items-center justify-between border-b border-surface-border pb-3">
            <h4 className="text-sm font-bold text-white flex items-center space-x-2">
              <Edit3 className="w-4 h-4 text-cyber-400" />
              <span>Draft Investigation Note or Case Hypothesis</span>
            </h4>
            <button
              onClick={() => setIsCreating(false)}
              className="text-xs text-slate-400 hover:text-white"
            >
              Cancel
            </button>
          </div>

          <form onSubmit={handleCreateNote} className="space-y-3 text-xs">
            <div>
              <label className="block text-slate-400 mb-1 font-mono">TITLE / HYPOTHESIS STATEMENT</label>
              <input
                type="text"
                required
                placeholder="e.g. Hypothesis C: Cross-Border Discrepancy in Wire Dispersal"
                value={newTitle}
                onChange={(e) => setNewTitle(e.target.value)}
                className="w-full bg-surface-card border border-surface-border text-white text-xs rounded-xl p-2.5 focus:outline-none focus:border-cyber-500 font-semibold"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1 font-mono">INVESTIGATIVE FINDINGS & CORROBORATING EVIDENCE</label>
              <textarea
                rows={4}
                required
                placeholder="Detail observations, cross-referenced evidence numbers [EVD-2026-001], and investigative next steps..."
                value={newContent}
                onChange={(e) => setNewContent(e.target.value)}
                className="w-full bg-surface-card border border-surface-border text-white text-xs rounded-xl p-2.5 focus:outline-none focus:border-cyber-500 leading-relaxed font-sans"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1 font-mono">TAGS (COMMA SEPARATED)</label>
              <input
                type="text"
                placeholder="HYPOTHESIS, ELA, TRANSACTION, VANCE"
                value={newTags}
                onChange={(e) => setNewTags(e.target.value)}
                className="w-full bg-surface-card border border-surface-border text-white text-xs rounded-xl p-2.5 focus:outline-none focus:border-cyber-500 font-mono"
              />
            </div>

            <div className="flex justify-end space-x-2 pt-2">
              <button
                type="button"
                onClick={() => setIsCreating(false)}
                className="px-4 py-2 rounded-xl bg-surface-card hover:bg-surface-card-hover text-slate-300 text-xs transition-colors"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="px-4 py-2 rounded-xl bg-cyber-500 hover:bg-cyber-400 text-slate-950 font-bold text-xs transition-colors shadow-glow"
              >
                {loading ? 'Saving...' : 'Save to Case Notebook'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Notes Grid */}
      {filteredNotes.length === 0 ? (
        <div className="glass-panel p-12 rounded-2xl border border-surface-border text-center space-y-3">
          <BookOpen className="w-10 h-10 text-slate-600 mx-auto" />
          <h4 className="text-sm font-bold text-white">No Notes or Hypotheses Found</h4>
          <p className="text-xs text-slate-400 max-w-md mx-auto">
            Pin analytical findings from Image Forensics, Document Intelligence, or AI Copilot, or create custom hypothesis notes.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredNotes.map((note) => (
            <div
              key={note.id}
              className={`glass-panel p-5 rounded-2xl border transition-all space-y-3 flex flex-col justify-between ${
                note.is_pinned
                  ? 'border-cyber-500/50 bg-cyber-950/10 shadow-glow'
                  : 'border-surface-border hover:border-slate-700'
              }`}
            >
              <div className="space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center space-x-2">
                    {note.source_type === 'FORENSIC_VECTOR' ? (
                      <Layers className="w-4 h-4 text-rose-400 shrink-0" />
                    ) : note.source_type === 'AI_COPILOT_PIN' ? (
                      <Sparkles className="w-4 h-4 text-cyber-400 shrink-0" />
                    ) : (
                      <BookOpen className="w-4 h-4 text-amber-400 shrink-0" />
                    )}
                    <h4 className="font-bold text-sm text-white leading-snug">{note.title}</h4>
                  </div>

                  <div className="flex items-center space-x-1 shrink-0">
                    <button
                      onClick={() => handleTogglePin(note)}
                      title={note.is_pinned ? 'Unpin note' : 'Pin note to top'}
                      className={`p-1.5 rounded-lg border transition-colors ${
                        note.is_pinned
                          ? 'bg-cyber-500/20 border-cyber-500 text-cyber-400'
                          : 'bg-surface-card border-surface-border text-slate-400 hover:text-white'
                      }`}
                    >
                      <Pin className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => handleDeleteNote(note.id)}
                      title="Delete note"
                      className="p-1.5 rounded-lg bg-surface-card border border-surface-border text-slate-400 hover:text-rose-400 transition-colors"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                <div className="text-xs text-slate-300 whitespace-pre-wrap leading-relaxed">
                  {note.content}
                </div>
              </div>

              <div className="pt-2 border-t border-surface-border/50 flex items-center justify-between text-[11px] text-slate-500 font-mono">
                <div className="flex flex-wrap gap-1">
                  {note.tags.map((tag) => (
                    <span
                      key={tag}
                      className="px-2 py-0.5 rounded bg-surface-card border border-surface-border text-slate-400 text-[10px]"
                    >
                      #{tag}
                    </span>
                  ))}
                </div>
                <span>{new Date(note.created_at).toLocaleDateString()}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
