import React, { useState, useEffect } from 'react';
import { Navbar } from './components/layout/Navbar';
import { Sidebar, ActiveTab } from './components/layout/Sidebar';
import { MissionControlView } from './components/mission/MissionControlView';
import { CustodyAuditLedger } from './components/custody/CustodyAuditLedger';
import { ImageForensicsView } from './components/forensics/ImageForensicsView';
import { DocumentForensicsView } from './components/forensics/DocumentForensicsView';
import { KnowledgeGraphView } from './components/graph/KnowledgeGraphView';
import { InteractiveTimelineView } from './components/timeline/InteractiveTimelineView';
import { AIChatView } from './components/chat/AIChatView';
import { InvestigationNotebookView } from './components/notes/InvestigationNotebookView';
import { ReportStudioView } from './components/reports/ReportStudioView';
import { CreateCaseModal } from './components/cases/CreateCaseModal';
import { UploadEvidenceModal } from './components/evidence/UploadEvidenceModal';
import { Case, Evidence, InvestigationNote } from './types';
import { api } from './services/api';

export function App() {
  const [cases, setCases] = useState<Case[]>([]);
  const [activeCase, setActiveCase] = useState<Case | null>(null);
  const [evidenceList, setEvidenceList] = useState<Evidence[]>([]);
  const [notes, setNotes] = useState<InvestigationNote[]>([]);
  const [activeTab, setActiveTab] = useState<ActiveTab>('overview');
  const [loading, setLoading] = useState<boolean>(true);

  // Modals
  const [isNewCaseModalOpen, setIsNewCaseModalOpen] = useState(false);
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);

  useEffect(() => {
    loadInitialData();
  }, []);

  useEffect(() => {
    if (activeCase) {
      loadCaseEvidence(activeCase.id);
      loadCaseNotes(activeCase.id);
    }
  }, [activeCase]);

  const loadInitialData = async () => {
    try {
      setLoading(true);
      const fetchedCases = await api.getCases();
      setCases(fetchedCases);
      if (fetchedCases.length > 0) {
        setActiveCase(fetchedCases[0]);
      }
    } catch (err) {
      console.error('Failed to load initial cases:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadCaseEvidence = async (caseId: string) => {
    try {
      const list = await api.getEvidenceByCase(caseId);
      setEvidenceList(list);
    } catch (err) {
      console.error('Failed to load case evidence:', err);
    }
  };

  const loadCaseNotes = async (caseId: string) => {
    try {
      const fetchedNotes = await api.getNotes(caseId);
      setNotes(fetchedNotes);
    } catch (err) {
      console.error('Failed to load case notes:', err);
    }
  };

  const handleCaseCreated = (newCase: Case) => {
    setCases((prev) => [newCase, ...prev]);
    setActiveCase(newCase);
    setActiveTab('overview');
  };

  const handleEvidenceUploaded = (newEvidence: Evidence) => {
    setEvidenceList((prev) => [newEvidence, ...prev]);
    if (activeCase) {
      setActiveCase({
        ...activeCase,
        evidence_count: activeCase.evidence_count + 1,
      });
    }
  };

  const handleNoteCreated = (newNote: InvestigationNote) => {
    setNotes((prev) => [newNote, ...prev.filter((n) => n.id !== newNote.id)]);
  };

  if (loading && cases.length === 0) {
    return (
      <div className="h-screen w-screen bg-[#080c14] flex flex-col items-center justify-center space-y-4 text-cyber-400 font-mono text-sm">
        <div className="w-12 h-12 border-2 border-cyber-500 border-t-transparent rounded-full animate-spin"></div>
        <div className="tracking-widest uppercase font-bold text-xs animate-pulse">
          INITIALIZING CASEMIND AI INVESTIGATION PLATFORM...
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#080c14] text-slate-100 flex flex-col bg-grid-pattern">
      {/* Top Navigation Bar */}
      <Navbar
        cases={cases}
        activeCase={activeCase}
        onSelectCase={(c) => setActiveCase(c)}
        onOpenNewCase={() => setIsNewCaseModalOpen(true)}
      />

      {/* Main Workspace Layout */}
      <div className="flex-1 flex overflow-hidden">
        {/* Sidebar */}
        <Sidebar
          activeTab={activeTab}
          onTabChange={setActiveTab}
          evidenceCount={evidenceList.length}
          entitiesCount={activeCase?.entity_count || 0}
          timelineCount={activeCase?.timeline_event_count || 0}
          notesCount={notes.length}
          onUploadClick={() => setIsUploadModalOpen(true)}
        />

        {/* Main Studio Viewport */}
        <main className="flex-1 overflow-y-auto p-6">
          {activeCase ? (
            <>
              {activeTab === 'overview' && (
                <MissionControlView
                  activeCase={activeCase}
                  evidenceList={evidenceList}
                  onNavigateTab={(tab) => setActiveTab(tab as ActiveTab)}
                  onUploadClick={() => setIsUploadModalOpen(true)}
                  onNoteCreated={handleNoteCreated}
                />
              )}

              {activeTab === 'custody' && (
                <CustodyAuditLedger
                  evidenceList={evidenceList}
                  onRefreshEvidence={() => loadCaseEvidence(activeCase.id)}
                />
              )}

              {activeTab === 'image-forensics' && (
                <ImageForensicsView
                  evidenceList={evidenceList}
                  caseId={activeCase.id}
                  onNoteCreated={handleNoteCreated}
                />
              )}

              {activeTab === 'doc-intelligence' && (
                <DocumentForensicsView evidenceList={evidenceList} />
              )}

              {activeTab === 'graph' && (
                <KnowledgeGraphView
                  caseId={activeCase.id}
                  onNoteCreated={handleNoteCreated}
                />
              )}

              {activeTab === 'timeline' && (
                <InteractiveTimelineView caseId={activeCase.id} />
              )}

              {activeTab === 'copilot' && (
                <AIChatView
                  caseId={activeCase.id}
                  evidenceList={evidenceList}
                  onNavigateTab={(tab) => setActiveTab(tab as ActiveTab)}
                  onNoteCreated={handleNoteCreated}
                />
              )}

              {activeTab === 'notebook' && (
                <InvestigationNotebookView
                  caseId={activeCase.id}
                  notes={notes}
                  onNotesChange={setNotes}
                  onNavigateTab={(tab) => setActiveTab(tab as ActiveTab)}
                />
              )}

              {activeTab === 'reports' && (
                <ReportStudioView activeCase={activeCase} />
              )}
            </>
          ) : (
            <div className="glass-panel p-12 rounded-2xl text-center">
              <h3 className="text-base font-bold text-white">No Active Case Selected</h3>
              <button
                onClick={() => setIsNewCaseModalOpen(true)}
                className="mt-4 bg-cyber-500 text-slate-950 font-bold px-4 py-2 rounded-xl text-xs"
              >
                Create First Investigation
              </button>
            </div>
          )}
        </main>
      </div>

      {/* Modals */}
      <CreateCaseModal
        isOpen={isNewCaseModalOpen}
        onClose={() => setIsNewCaseModalOpen(false)}
        onCaseCreated={handleCaseCreated}
      />

      {activeCase && (
        <UploadEvidenceModal
          isOpen={isUploadModalOpen}
          caseId={activeCase.id}
          onClose={() => setIsUploadModalOpen(false)}
          onEvidenceUploaded={handleEvidenceUploaded}
        />
      )}
    </div>
  );
}

export default App;
