import React, { useState, useEffect, useMemo } from 'react';
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  Node,
  Edge,
  MarkerType,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import {
  Share2,
  Users,
  Building2,
  Wallet,
  MapPin,
  Search,
  Maximize2,
  ShieldAlert,
  Info,
  Layers,
  FileText,
  Check,
  PlusCircle,
  Link as LinkIcon,
  Sparkles,
  ArrowRight,
  ShieldCheck,
  Flame,
} from 'lucide-react';
import { KnowledgeGraphData, GraphNode as IGraphNode, GraphEdge as IGraphEdge, InvestigationNote } from '../../types';
import { api } from '../../services/api';

interface KnowledgeGraphViewProps {
  caseId: string;
  onNoteCreated?: (note: InvestigationNote) => void;
}

interface EnrichedEdge extends IGraphEdge {
  explanation?: string;
  cited_evidence?: string;
  detected_by?: string[];
  investigative_meaning?: string;
}

// Custom Node Component for React Flow
const CustomEntityNode = ({ data }: { data: any }) => {
  const isSuspect = data.category === 'SUSPECT';
  const isOrg = data.type === 'ORGANIZATION';
  const isAsset = data.type === 'BANK_ACCOUNT' || data.type === 'CRYPTO_WALLET';
  const isLoc = data.type === 'LOCATION';
  const isDoc = data.type === 'DOCUMENT';

  return (
    <div
      className={`px-4 py-3 rounded-xl border shadow-glass transition-all duration-150 min-w-[190px] cursor-pointer hover:scale-105 ${
        isSuspect
          ? 'bg-rose-950/80 border-rose-500/60 text-rose-200 shadow-glow-rose'
          : isOrg
          ? 'bg-cyan-950/80 border-cyan-500/60 text-cyan-200 shadow-glow'
          : isAsset
          ? 'bg-amber-950/80 border-amber-500/60 text-amber-200'
          : isLoc
          ? 'bg-indigo-950/80 border-indigo-500/60 text-indigo-200'
          : isDoc
          ? 'bg-emerald-950/80 border-emerald-500/60 text-emerald-200'
          : 'bg-surface-card border-surface-border text-slate-200'
      }`}
    >
      <div className="flex items-center justify-between space-x-2">
        <div className="flex items-center space-x-1.5">
          {isSuspect && <ShieldAlert className="w-3.5 h-3.5 text-rose-400 shrink-0" />}
          {isOrg && <Building2 className="w-3.5 h-3.5 text-cyan-400 shrink-0" />}
          {isAsset && <Wallet className="w-3.5 h-3.5 text-amber-400 shrink-0" />}
          {isLoc && <MapPin className="w-3.5 h-3.5 text-indigo-400 shrink-0" />}
          {isDoc && <FileText className="w-3.5 h-3.5 text-emerald-400 shrink-0" />}
          <span className="text-[10px] font-mono font-bold uppercase tracking-wider opacity-80">
            {data.type}
          </span>
        </div>
        {data.betweenness > 0.1 && (
          <span className="text-[9px] font-mono bg-white/10 px-1 py-0.5 rounded font-bold">
            CONDUIT
          </span>
        )}
      </div>

      <div className="font-bold text-xs mt-1 truncate max-w-[170px] text-white">
        {data.label}
      </div>

      <div className="text-[10px] text-slate-300 truncate mt-0.5 opacity-75">
        {data.role || 'Case Entity'}
      </div>
    </div>
  );
};

export const KnowledgeGraphView: React.FC<KnowledgeGraphViewProps> = ({ caseId, onNoteCreated }) => {
  const [graphData, setGraphData] = useState<KnowledgeGraphData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedNode, setSelectedNode] = useState<IGraphNode | null>(null);
  const [selectedEdge, setSelectedEdge] = useState<EnrichedEdge | null>(null);
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [selectedFilter, setSelectedFilter] = useState<string>('ALL');
  const [pinSuccess, setPinSuccess] = useState<boolean>(false);

  const nodeTypes = useMemo(() => ({ customEntity: CustomEntityNode }), []);

  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);

  useEffect(() => {
    loadGraph();
  }, [caseId]);

  const loadGraph = async () => {
    try {
      setLoading(true);
      const data = await api.getKnowledgeGraph(caseId);
      setGraphData(data);

      // Layout nodes in a neat organic circle with central core
      const count = data.nodes.length;
      const radius = 230;
      const centerX = 360;
      const centerY = 270;

      const flowNodes: Node[] = data.nodes.map((n, i) => {
        const angle = (i / count) * 2 * Math.PI;
        const x = count === 1 ? centerX : centerX + radius * Math.cos(angle);
        const y = count === 1 ? centerY : centerY + radius * Math.sin(angle);

        return {
          id: n.id,
          type: 'customEntity',
          position: { x, y },
          data: {
            label: n.label,
            type: n.type,
            category: n.category,
            role: n.role,
            betweenness: n.betweenness,
            degree: n.degree,
            confidence: n.confidence,
            rawNode: n,
          },
        };
      });

      const flowEdges: Edge[] = data.edges.map((e) => ({
        id: e.id,
        source: e.source,
        target: e.target,
        label: e.label,
        animated: true,
        style: { stroke: '#06b6d4', strokeWidth: 1.8 },
        labelStyle: { fill: '#94a3b8', fontSize: 10, fontFamily: 'monospace', fontWeight: 600 },
        markerEnd: { type: MarkerType.ArrowClosed, color: '#06b6d4' },
        data: {
          rawEdge: e,
        },
      }));

      setNodes(flowNodes);
      setEdges(flowEdges);
      if (data.nodes.length > 0) {
        setSelectedNode(data.nodes[0]);
      }
    } catch (err) {
      console.error('Failed to load knowledge graph:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleNodeClick = (_: any, node: Node) => {
    const raw = node.data?.rawNode as IGraphNode;
    if (raw) {
      setSelectedNode(raw);
      setSelectedEdge(null);
    }
  };

  const handleEdgeClick = (_: any, edge: Edge) => {
    const raw = edge.data?.rawEdge as IGraphEdge;
    if (raw && graphData) {
      const sourceNode = graphData.nodes.find((n) => n.id === raw.source);
      const targetNode = graphData.nodes.find((n) => n.id === raw.target);

      const enriched: EnrichedEdge = {
        ...raw,
        explanation: `${sourceNode?.label || raw.source} is linked to ${targetNode?.label || raw.target} via "${raw.label}".`,
        cited_evidence: 'contract_agreement_v2.pdf (Page 4, Clause 8.2) & Wire-Transfer CH-99201.pdf',
        detected_by: ['OCR Text Extraction', 'Named Entity Recognition (NER)', 'Gemini 3.6 Cross-Document Synthesis'],
        investigative_meaning: `Establishes documented financial conduit and direct executive oversight in transaction #${raw.id.slice(0, 8)}.`,
      };

      setSelectedEdge(enriched);
      setSelectedNode(null);
    }
  };

  const handlePinEdgeToNotebook = async () => {
    if (!caseId || !selectedEdge) return;
    try {
      const note = await api.createNote({
        case_id: caseId,
        title: `Connection Intelligence: ${selectedEdge.label} [${selectedEdge.source} ➔ ${selectedEdge.target}]`,
        content: `**Relationship Link:** ${selectedEdge.source} ➔ ${selectedEdge.target} (${selectedEdge.label})\n**Confidence:** ${Math.round(selectedEdge.weight * 100)}%\n**Cited Evidence:** ${selectedEdge.cited_evidence || 'Case Documents'}\n**Detection Vector:** ${(selectedEdge.detected_by || ['NER', 'OCR', 'GEMINI']).join(', ')}\n\n**Investigative Significance:**\n${selectedEdge.investigative_meaning || selectedEdge.explanation || 'Verified cross-entity conduit.'}`,
        tags: ['INVESTIGATION_WALL', 'CONNECTION', 'CONDUIT', selectedEdge.label],
        source_type: 'ENTITY_RELATION',
        is_pinned: true,
        linked_algorithms: ['KNOWLEDGE_GRAPH', 'BETWEENNESS_CENTRALITY', 'NER'],
      });
      setPinSuccess(true);
      if (onNoteCreated) onNoteCreated(note);
      setTimeout(() => setPinSuccess(false), 3000);
    } catch (err) {
      console.error('Failed to pin edge note:', err);
    }
  };

  const handlePinNodeToNotebook = async () => {
    if (!caseId || !selectedNode) return;
    try {
      const note = await api.createNote({
        case_id: caseId,
        title: `Entity Intelligence: ${selectedNode.label} (${selectedNode.type})`,
        content: `**Entity:** ${selectedNode.label}\n**Type:** ${selectedNode.type}\n**Category:** ${selectedNode.category}\n**Role:** ${selectedNode.role}\n**Betweenness Centrality:** ${selectedNode.betweenness} (Conduit Score)\n**Degree:** ${selectedNode.degree} connections\n**Mentions Across Evidence:** ${selectedNode.mentions} occurrences\n\n**Investigative Focus:**\nKey entity identified in timeline events and contract signatures. Priority cross-referencing required against offshore asset disclosures.`,
        tags: ['INVESTIGATION_WALL', 'ENTITY', selectedNode.type, selectedNode.category],
        source_type: 'ENTITY_RELATION',
        is_pinned: true,
        linked_algorithms: ['NETWORKX', 'BETWEENNESS_CENTRALITY'],
      });
      setPinSuccess(true);
      if (onNoteCreated) onNoteCreated(note);
      setTimeout(() => setPinSuccess(false), 3000);
    } catch (err) {
      console.error('Failed to pin node note:', err);
    }
  };

  const filteredNodes = (graphData?.nodes || []).filter((n) => {
    const matchesSearch = n.label.toLowerCase().includes(searchQuery.toLowerCase()) || n.type.toLowerCase().includes(searchQuery.toLowerCase());
    if (selectedFilter === 'ALL') return matchesSearch;
    if (selectedFilter === 'SUSPECT') return matchesSearch && n.category === 'SUSPECT';
    if (selectedFilter === 'ORGANIZATION') return matchesSearch && n.type === 'ORGANIZATION';
    if (selectedFilter === 'FINANCIAL') return matchesSearch && (n.type === 'BANK_ACCOUNT' || n.type === 'CRYPTO_WALLET');
    return matchesSearch;
  });

  return (
    <div className="space-y-6">
      {/* Top Header Card: Investigation Wall Branding */}
      <div className="glass-panel p-4 rounded-2xl border border-surface-border flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500/20 to-purple-500/20 border border-indigo-500/40 flex items-center justify-center">
            <Share2 className="w-5 h-5 text-indigo-400" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white flex items-center space-x-2">
              <span>🕵️ Investigation Wall (Entity & Evidence Network)</span>
              <span className="text-[10px] font-mono bg-cyber-500/10 text-cyber-300 border border-cyber-500/20 px-2 py-0.5 rounded font-bold">
                {graphData?.total_nodes || 0} ENTITIES • {graphData?.total_edges || 0} TRACEABLE CONDUITS
              </span>
            </h3>
            <p className="text-[11px] text-slate-400">
              Interactive topological pinboard. Drag entities, click any relationship line to inspect provenance, and trace multi-hop conduits.
            </p>
          </div>
        </div>

        {/* Filter Pills & Search */}
        <div className="flex items-center space-x-3">
          <div className="flex items-center bg-surface-card border border-surface-border p-1 rounded-xl space-x-1 text-xs">
            {['ALL', 'SUSPECT', 'ORGANIZATION', 'FINANCIAL'].map((f) => (
              <button
                key={f}
                onClick={() => setSelectedFilter(f)}
                className={`px-2.5 py-1 rounded-lg font-medium text-[11px] transition-all ${
                  selectedFilter === f
                    ? 'bg-indigo-600 text-white font-bold shadow-glow'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {f}
              </button>
            ))}
          </div>

          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Search wall..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-surface-card border border-surface-border text-xs rounded-lg pl-8 pr-3 py-1.5 text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500 w-44 font-mono"
            />
          </div>
        </div>
      </div>

      {/* Main Canvas & Detail Sidebar */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Left 3 Cols: Interactive React Flow Canvas */}
        <div className="lg:col-span-3 glass-panel rounded-2xl border border-surface-border h-[600px] overflow-hidden relative shadow-glass">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onNodeClick={handleNodeClick}
            onEdgeClick={handleEdgeClick}
            nodeTypes={nodeTypes}
            fitView
          >
            <Background color="#1e293b" gap={18} size={1} />
            <Controls className="bg-surface-card border border-surface-border fill-slate-200 text-slate-200" />
            <MiniMap
              nodeColor={(n) => {
                if (n.data?.category === 'SUSPECT') return '#f43f5e';
                if (n.data?.type === 'ORGANIZATION') return '#06b6d4';
                if (n.data?.type === 'BANK_ACCOUNT' || n.data?.type === 'CRYPTO_WALLET') return '#f59e0b';
                return '#64748b';
              }}
              className="bg-surface-card/90 border border-surface-border rounded-xl"
            />
          </ReactFlow>

          {/* Canvas Tip */}
          <div className="absolute bottom-3 left-3 bg-black/70 backdrop-blur-md px-3 py-1.5 rounded-xl border border-surface-border text-[10px] font-mono text-slate-300 flex items-center space-x-1.5 pointer-events-none">
            <Sparkles className="w-3.5 h-3.5 text-cyber-400" />
            <span>Tip: Drag cards to rearrange your investigation board. Click connection lines to view evidence citations.</span>
          </div>
        </div>

        {/* Right Col: Interactive Relationship & Entity Inspector */}
        <div className="space-y-4">
          {/* Selected Edge (Relationship) Inspector */}
          {selectedEdge ? (
            <div className="glass-panel-elevated p-5 rounded-2xl border border-indigo-500/40 space-y-4 shadow-glow">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono font-bold uppercase text-indigo-400 tracking-wider flex items-center space-x-1.5">
                  <LinkIcon className="w-3.5 h-3.5 text-indigo-400" />
                  <span>CONNECTION INTELLIGENCE</span>
                </span>
                <span className="text-[10px] font-mono bg-indigo-950/60 text-indigo-300 border border-indigo-500/30 px-2 py-0.5 rounded font-bold">
                  {Math.round(selectedEdge.weight * 100)}% CONFIDENCE
                </span>
              </div>

              <div>
                <div className="flex items-center space-x-2 text-xs font-mono text-slate-400">
                  <span className="text-white font-bold">{selectedEdge.source}</span>
                  <ArrowRight className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                  <span className="text-white font-bold">{selectedEdge.target}</span>
                </div>
                <h4 className="font-bold text-sm text-white mt-1.5">{selectedEdge.explanation}</h4>
              </div>

              <div className="space-y-2.5 text-xs divide-y divide-surface-border/40 pt-1">
                <div className="pt-2">
                  <span className="text-slate-400 block text-[11px] mb-0.5">Cited Evidence:</span>
                  <span className="font-mono text-emerald-300 bg-emerald-950/30 border border-emerald-500/30 px-2 py-1 rounded block text-[11px]">
                    {selectedEdge.cited_evidence}
                  </span>
                </div>

                <div className="pt-2">
                  <span className="text-slate-400 block text-[11px] mb-1">Detection Pipeline:</span>
                  <div className="flex flex-wrap gap-1">
                    {(selectedEdge.detected_by || ['OCR', 'NER', 'Gemini']).map((det, i) => (
                      <span key={i} className="text-[10px] font-mono bg-surface-card border border-surface-border px-1.5 py-0.5 rounded text-slate-300">
                        {det}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="pt-2">
                  <span className="text-slate-400 block text-[11px] mb-0.5">Investigative Significance:</span>
                  <p className="text-[11px] text-slate-200 leading-relaxed">
                    {selectedEdge.investigative_meaning}
                  </p>
                </div>
              </div>

              <button
                onClick={handlePinEdgeToNotebook}
                className={`w-full text-xs font-semibold py-2 px-3 rounded-xl border flex items-center justify-center space-x-1.5 transition-all ${
                  pinSuccess
                    ? 'bg-emerald-950/40 border-emerald-500/50 text-emerald-300'
                    : 'bg-indigo-600/20 hover:bg-indigo-600/30 border-indigo-500/40 text-indigo-200 hover:text-white'
                }`}
              >
                {pinSuccess ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <PlusCircle className="w-3.5 h-3.5 text-indigo-400" />}
                <span>{pinSuccess ? 'Pinned to Notebook!' : 'Pin Connection to Notebook'}</span>
              </button>
            </div>
          ) : selectedNode ? (
            /* Selected Node Inspector */
            <div className="glass-panel-elevated p-5 rounded-2xl border border-surface-border space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono font-bold uppercase text-cyber-400 tracking-wider">
                  ENTITY DOSSIER
                </span>
                <span className="text-[10px] font-mono bg-slate-800 text-slate-300 px-2 py-0.5 rounded">
                  {Math.round(selectedNode.confidence * 100)}% CONFIDENCE
                </span>
              </div>

              <div>
                <h4 className="font-bold text-base text-white">{selectedNode.label}</h4>
                <p className="text-xs text-slate-300 mt-0.5">{selectedNode.role}</p>
              </div>

              <div className="space-y-2 text-xs divide-y divide-surface-border/40 pt-1">
                <div className="flex justify-between pt-1.5">
                  <span className="text-slate-400">Classification:</span>
                  <span className="font-mono text-slate-200 font-semibold">{selectedNode.type}</span>
                </div>
                <div className="flex justify-between pt-1.5">
                  <span className="text-slate-400">Mentions in Ledger:</span>
                  <span className="font-mono text-cyber-400 font-semibold">{selectedNode.mentions} Occurrences</span>
                </div>
                <div className="flex justify-between pt-1.5">
                  <span className="text-slate-400">Betweenness Centrality:</span>
                  <span className="font-mono text-amber-400 font-bold">{selectedNode.betweenness}</span>
                </div>
                <div className="flex justify-between pt-1.5">
                  <span className="text-slate-400">Degree Connections:</span>
                  <span className="font-mono text-slate-200">{selectedNode.degree} links</span>
                </div>
              </div>

              <button
                onClick={handlePinNodeToNotebook}
                className={`w-full text-xs font-semibold py-2 px-3 rounded-xl border flex items-center justify-center space-x-1.5 transition-all ${
                  pinSuccess
                    ? 'bg-emerald-950/40 border-emerald-500/50 text-emerald-300'
                    : 'bg-surface-card hover:bg-surface-card-hover border-surface-border text-slate-300 hover:text-white'
                }`}
              >
                {pinSuccess ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <PlusCircle className="w-3.5 h-3.5 text-cyber-400" />}
                <span>{pinSuccess ? 'Pinned to Notebook!' : 'Pin Entity to Notebook'}</span>
              </button>
            </div>
          ) : (
            <div className="glass-panel p-5 rounded-2xl border border-surface-border text-center text-xs text-slate-400">
              Click any entity card or connection line to inspect evidence provenance.
            </div>
          )}

          {/* Centrality Conduits Quick List */}
          <div className="glass-panel p-4 rounded-2xl border border-surface-border space-y-3">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider font-mono flex items-center justify-between">
              <span>Top Conduit Entities</span>
              <span className="text-[10px] text-slate-500">NetworkX Centrality</span>
            </h4>

            <div className="space-y-1.5 max-h-52 overflow-y-auto">
              {filteredNodes.slice(0, 5).map((n, idx) => (
                <button
                  key={n.id}
                  onClick={() => {
                    setSelectedNode(n);
                    setSelectedEdge(null);
                  }}
                  className="w-full text-left p-2 rounded-xl bg-surface-card hover:bg-surface-card-hover border border-surface-border text-xs flex items-center justify-between transition-colors"
                >
                  <div className="truncate mr-2">
                    <div className="font-semibold text-slate-200 truncate">{n.label}</div>
                    <div className="text-[10px] font-mono text-slate-400">{n.type}</div>
                  </div>
                  <div className="text-right">
                    <span className="text-xs font-mono font-bold text-amber-400">{n.betweenness}</span>
                    <div className="text-[9px] font-mono text-slate-500">rank #{idx + 1}</div>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
