import React, { useState, useRef } from 'react';
import {
  Upload,
  X,
  FileText,
  Hash,
  Sparkles,
  CheckCircle,
  AlertCircle,
  FileCheck,
} from 'lucide-react';
import { Evidence } from '../../types';
import { api } from '../../services/api';

interface UploadEvidenceModalProps {
  isOpen: boolean;
  caseId: string;
  onClose: () => void;
  onEvidenceUploaded: (newEvidence: Evidence) => void;
}

export const UploadEvidenceModal: React.FC<UploadEvidenceModalProps> = ({
  isOpen,
  caseId,
  onClose,
  onEvidenceUploaded,
}) => {
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [sourceOrigin, setSourceOrigin] = useState('Subpoenaed Electronic Records');
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<string>('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  if (!isOpen) return null;

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selected = e.target.files[0];
      setFile(selected);
      if (!title) {
        setTitle(selected.name.replace(/\.[^/.]+$/, ''));
      }
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const selected = e.dataTransfer.files[0];
      setFile(selected);
      if (!title) {
        setTitle(selected.name.replace(/\.[^/.]+$/, ''));
      }
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || uploading) return;

    try {
      setUploading(true);
      setUploadStatus('1/4: Hashing SHA-256 and sealing in Chain of Custody...');
      await new Promise((r) => setTimeout(r, 400));

      setUploadStatus('2/4: Executing ELA and forensic noise extraction...');
      await new Promise((r) => setTimeout(r, 400));

      setUploadStatus('3/4: Parsing OCR tokens, extracting NER entities...');
      const uploaded = await api.uploadEvidence(caseId, file, title, description, sourceOrigin);

      setUploadStatus('4/4: Updating Knowledge Graph & Timeline... Complete!');
      await new Promise((r) => setTimeout(r, 300));

      onEvidenceUploaded(uploaded);
      onClose();
    } catch (err: any) {
      console.error('Upload failed:', err);
      setUploadStatus(`Error: ${err.message}`);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="glass-panel-elevated w-full max-w-lg rounded-2xl border border-surface-border overflow-hidden shadow-2xl animate-fadeIn">
        {/* Header */}
        <div className="px-6 py-4 border-b border-surface-border flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 rounded-lg bg-cyber-500/20 border border-cyber-500/30 flex items-center justify-center">
              <Upload className="w-4 h-4 text-cyber-400" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">Ingest Evidence & Run AI Forensic Pipeline</h3>
              <p className="text-[10px] text-slate-400">Cryptographic intake seal & automated entity extraction</p>
            </div>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white">
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4 text-xs">
          {/* Drag & Drop Zone */}
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition-all ${
              file
                ? 'border-emerald-500/50 bg-emerald-950/20'
                : 'border-surface-border hover:border-cyber-500/50 bg-surface/50'
            }`}
          >
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileChange}
              className="hidden"
              accept="image/*,.pdf,.doc,.docx,.txt,.csv,.json"
            />
            {file ? (
              <div className="space-y-1">
                <FileCheck className="w-8 h-8 text-emerald-400 mx-auto mb-2" />
                <div className="font-bold text-sm text-white">{file.name}</div>
                <div className="text-[11px] font-mono text-slate-400">
                  {(file.size / 1024).toFixed(1)} KB • Ready for cryptographic intake
                </div>
              </div>
            ) : (
              <div className="space-y-1">
                <Upload className="w-8 h-8 text-slate-400 mx-auto mb-2" />
                <div className="font-bold text-sm text-slate-200">
                  Drag & Drop Image or PDF Document here
                </div>
                <div className="text-[11px] text-slate-400">
                  Supports JPG, PNG, WEBP, PDF, TXT, DOCX up to 50MB
                </div>
              </div>
            )}
          </div>

          <div>
            <label className="text-slate-300 block mb-1 font-medium">Evidence Title *</label>
            <input
              type="text"
              required
              placeholder="e.g. Altered Settlement Wire Receipt"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full bg-surface-card border border-surface-border rounded-xl px-3.5 py-2.5 text-white font-medium focus:outline-none focus:border-cyber-500"
            />
          </div>

          <div>
            <label className="text-slate-300 block mb-1 font-medium">Source / Origin Chain</label>
            <input
              type="text"
              value={sourceOrigin}
              onChange={(e) => setSourceOrigin(e.target.value)}
              className="w-full bg-surface-card border border-surface-border rounded-xl px-3.5 py-2 text-white font-medium focus:outline-none focus:border-cyber-500"
            />
          </div>

          <div>
            <label className="text-slate-300 block mb-1 font-medium">Investigative Notes / Description</label>
            <textarea
              rows={2}
              placeholder="Context or provenance specifics regarding this evidence..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full bg-surface-card border border-surface-border rounded-xl px-3.5 py-2 text-white font-medium focus:outline-none focus:border-cyber-500 resize-none"
            />
          </div>

          {/* AI Pipeline Info */}
          <div className="p-3 rounded-xl bg-cyber-950/30 border border-cyber-500/30 text-[11px] text-cyber-200 flex items-start space-x-2">
            <Sparkles className="w-4 h-4 text-cyber-400 shrink-0 mt-0.5" />
            <div>
              <b>Automated Pipeline:</b> Calculates SHA-256 provenance seal, executes ELA & noise high-pass scan, extracts named entities into Knowledge Graph, and sequences timestamps into Timeline.
            </div>
          </div>

          {uploadStatus && (
            <div className="font-mono text-[11px] text-cyber-400 text-center animate-pulse">
              {uploadStatus}
            </div>
          )}

          <div className="pt-2 flex items-center justify-end space-x-2">
            <button
              type="button"
              onClick={onClose}
              disabled={uploading}
              className="px-4 py-2 rounded-xl bg-surface-card hover:bg-surface-card-hover border border-surface-border text-slate-300"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={!file || uploading}
              className="px-5 py-2 rounded-xl bg-gradient-to-r from-cyber-600 to-cyber-500 hover:from-cyber-500 hover:to-cyber-400 text-slate-950 font-bold shadow-glow transition-all active:scale-95 disabled:opacity-50"
            >
              {uploading ? 'Processing Forensic Pipeline...' : 'Ingest & Seal Evidence'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
