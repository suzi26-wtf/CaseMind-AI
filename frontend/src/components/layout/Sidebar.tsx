import React from 'react';
import {
  FolderKanban,
  ShieldCheck,
  Image as ImageIcon,
  FileCode2,
  Share2,
  Clock,
  Bot,
  FileSpreadsheet,
  PlusCircle,
  Hash,
} from 'lucide-react';

export type ActiveTab =
  | 'overview'
  | 'custody'
  | 'image-forensics'
  | 'doc-intelligence'
  | 'graph'
  | 'timeline'
  | 'copilot'
  | 'notebook'
  | 'reports';

interface SidebarProps {
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
  evidenceCount: number;
  entitiesCount: number;
  timelineCount: number;
  notesCount?: number;
  onUploadClick: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  onTabChange,
  evidenceCount,
  entitiesCount,
  timelineCount,
  notesCount = 0,
  onUploadClick,
}) => {
  const navItems: Array<{
    id: ActiveTab;
    label: string;
    icon: React.ReactNode;
    badge?: string | number;
    highlight?: boolean;
  }> = [
    {
      id: 'overview',
      label: 'Mission Control',
      icon: <FolderKanban className="w-4 h-4 text-cyber-400" />,
      badge: 'LIVE',
      highlight: true,
    },
    {
      id: 'custody',
      label: 'Chain of Custody',
      icon: <ShieldCheck className="w-4 h-4 text-emerald-400" />,
      badge: 'VERIFIED',
      highlight: true,
    },
    {
      id: 'image-forensics',
      label: 'Image Forensics (ELA)',
      icon: <ImageIcon className="w-4 h-4 text-rose-400" />,
    },
    {
      id: 'doc-intelligence',
      label: 'PDF & Document Intel',
      icon: <FileCode2 className="w-4 h-4 text-cyan-400" />,
    },
    {
      id: 'graph',
      label: 'Investigation Wall',
      icon: <Share2 className="w-4 h-4 text-indigo-400" />,
      badge: entitiesCount,
    },
    {
      id: 'timeline',
      label: 'Dynamic Timeline',
      icon: <Clock className="w-4 h-4 text-amber-400" />,
      badge: timelineCount,
    },
    {
      id: 'copilot',
      label: 'AI Detective Partner',
      icon: <Bot className="w-4 h-4 text-purple-400" />,
      badge: 'GEMINI 3.6',
    },
    {
      id: 'notebook',
      label: 'Detective Notebook',
      icon: <FileCode2 className="w-4 h-4 text-amber-400" />,
      badge: notesCount,
    },
    {
      id: 'reports',
      label: 'Executive Dossier',
      icon: <FileSpreadsheet className="w-4 h-4 text-emerald-400" />,
      badge: 'PDF',
    },
  ];

  return (
    <aside className="w-64 border-r border-surface-border bg-surface flex flex-col justify-between shrink-0 h-[calc(100vh-4rem)]">
      {/* Navigation List */}
      <div className="p-3 space-y-1 overflow-y-auto">
        <div className="px-3 py-2 text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400">
          Investigation Modules
        </div>

        {navItems.map((item) => {
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onTabChange(item.id)}
              className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-medium transition-all duration-150 ${
                isActive
                  ? 'bg-cyber-500/15 text-cyber-400 border border-cyber-500/30 shadow-glow font-semibold'
                  : 'text-slate-300 hover:bg-surface-card hover:text-white border border-transparent'
              }`}
            >
              <div className="flex items-center space-x-2.5 truncate">
                <span className={isActive ? 'text-cyber-400' : 'text-slate-400'}>{item.icon}</span>
                <span className="truncate">{item.label}</span>
              </div>

              {item.badge !== undefined && (
                <span
                  className={`text-[10px] font-mono px-1.5 py-0.5 rounded font-semibold ${
                    item.highlight
                      ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                      : isActive
                      ? 'bg-cyber-500/25 text-cyber-300'
                      : 'bg-slate-800 text-slate-400'
                  }`}
                >
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* Upload Action Button */}
      <div className="p-4 border-t border-surface-border bg-surface/50">
        <button
          onClick={onUploadClick}
          className="w-full bg-gradient-to-r from-cyber-600 to-cyber-500 hover:from-cyber-500 hover:to-cyber-400 text-slate-950 font-bold py-2.5 px-4 rounded-xl text-xs flex items-center justify-center space-x-2 shadow-glow transition-all duration-200 cursor-pointer active:scale-[0.98]"
        >
          <PlusCircle className="w-4 h-4" />
          <span>Ingest New Evidence</span>
        </button>
        <div className="mt-2 text-center text-[10px] font-mono text-slate-400 flex items-center justify-center space-x-1">
          <Hash className="w-3 h-3 text-emerald-400" />
          <span>Auto SHA-256 Custody Seal</span>
        </div>
      </div>
    </aside>
  );
};
