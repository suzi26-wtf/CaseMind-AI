import React, { useState } from 'react';
import { X, FolderPlus, Shield } from 'lucide-react';
import { Case, Priority, SecurityClearance } from '../../types';
import { api } from '../../services/api';

interface CreateCaseModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCaseCreated: (newCase: Case) => void;
}

export const CreateCaseModal: React.FC<CreateCaseModalProps> = ({
  isOpen,
  onClose,
  onCaseCreated,
}) => {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState<Priority>('HIGH');
  const [clearance, setClearance] = useState<SecurityClearance>('TOP_SECRET');
  const [tagsInput, setTagsInput] = useState('Financial Fraud, Document Forgery, Offshore');
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || loading) return;

    try {
      setLoading(true);
      const tags = tagsInput.split(',').map((t) => t.trim()).filter(Boolean);
      const created = await api.createCase({
        title,
        description,
        priority,
        security_clearance: clearance,
        tags,
      });
      onCaseCreated(created);
      onClose();
    } catch (err) {
      console.error('Failed to create case:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="glass-panel-elevated w-full max-w-lg rounded-2xl border border-surface-border overflow-hidden shadow-2xl animate-fadeIn">
        <div className="px-6 py-4 border-b border-surface-border flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 rounded-lg bg-cyber-500/20 border border-cyber-500/30 flex items-center justify-center">
              <FolderPlus className="w-4 h-4 text-cyber-400" />
            </div>
            <h3 className="text-sm font-bold text-white">Create New Investigation Case</h3>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white">
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4 text-xs">
          <div>
            <label className="text-slate-300 block mb-1 font-medium">Investigation Title *</label>
            <input
              type="text"
              required
              placeholder="e.g. Operation Vanguard: Crypto Laundering & Spliced Invoices"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full bg-surface-card border border-surface-border rounded-xl px-3.5 py-2.5 text-white font-medium focus:outline-none focus:border-cyber-500"
            />
          </div>

          <div>
            <label className="text-slate-300 block mb-1 font-medium">Case Synopsis</label>
            <textarea
              rows={3}
              placeholder="Provide context on suspected actors, jurisdictions, and allegations..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full bg-surface-card border border-surface-border rounded-xl px-3.5 py-2 text-white font-medium focus:outline-none focus:border-cyber-500 resize-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-slate-300 block mb-1 font-medium">Priority Level</label>
              <select
                value={priority}
                onChange={(e) => setPriority(e.target.value as Priority)}
                className="w-full bg-surface-card border border-surface-border rounded-xl px-3 py-2 text-white font-semibold focus:outline-none focus:border-cyber-500"
              >
                <option value="CRITICAL">CRITICAL</option>
                <option value="HIGH">HIGH</option>
                <option value="MEDIUM">MEDIUM</option>
                <option value="LOW">LOW</option>
              </select>
            </div>

            <div>
              <label className="text-slate-300 block mb-1 font-medium">Security Clearance</label>
              <select
                value={clearance}
                onChange={(e) => setClearance(e.target.value as SecurityClearance)}
                className="w-full bg-surface-card border border-surface-border rounded-xl px-3 py-2 text-white font-semibold focus:outline-none focus:border-cyber-500"
              >
                <option value="TOP_SECRET">TOP_SECRET // NOFORN</option>
                <option value="SECRET">SECRET</option>
                <option value="CONFIDENTIAL">CONFIDENTIAL</option>
                <option value="RESTRICTED">RESTRICTED</option>
              </select>
            </div>
          </div>

          <div>
            <label className="text-slate-300 block mb-1 font-medium">Investigation Tags (comma-separated)</label>
            <input
              type="text"
              value={tagsInput}
              onChange={(e) => setTagsInput(e.target.value)}
              className="w-full bg-surface-card border border-surface-border rounded-xl px-3.5 py-2 text-white font-medium focus:outline-none focus:border-cyber-500"
            />
          </div>

          <div className="pt-2 flex items-center justify-end space-x-2">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl bg-surface-card hover:bg-surface-card-hover border border-surface-border text-slate-300"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-5 py-2 rounded-xl bg-gradient-to-r from-cyber-600 to-cyber-500 hover:from-cyber-500 hover:to-cyber-400 text-slate-950 font-bold shadow-glow transition-all active:scale-95 disabled:opacity-50"
            >
              {loading ? 'Initializing Workspace...' : 'Create Investigation'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
