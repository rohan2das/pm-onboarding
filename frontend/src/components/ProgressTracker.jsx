import React from 'react';
import { FileText, Bot, FileSpreadsheet, CheckCircle, Loader2, Database, Layers } from 'lucide-react';

export default function ProgressTracker({ activeStage, batchStatuses, provider, modelName }) {
  // Pipeline stages definition
  const pipelineStages = [
    { id: 'parsing',    title: 'Stage 1: Document Parsing',     desc: 'Extracting raw text from PDF/DOCX',             icon: FileText },
    { id: 'embedding',  title: 'Stage 2: Embedding & Indexing', desc: 'Chunking text & building vector search index',   icon: Database },
    { id: 'extraction', title: 'Stage 3: Batched AI Extraction', desc: `5-pass RAG extraction via ${provider === 'local' ? (modelName || 'Ollama') : 'Gemini Cloud'}`, icon: Bot },
    { id: 'excel',      title: 'Stage 4: Excel Writing',        desc: 'Populating template & computing metrics',        icon: FileSpreadsheet },
  ];

  const stageOrder = ['parsing', 'embedding', 'extraction', 'excel', 'completed'];

  const getStageStatus = (stageId) => {
    if (activeStage === 'completed') return 'completed';
    if (activeStage === stageId) return 'active';
    const currentIdx = stageOrder.indexOf(activeStage);
    const stageIdx = stageOrder.indexOf(stageId);
    if (stageIdx < currentIdx) return 'completed';
    return 'pending';
  };

  const getProgressPercentage = () => {
    switch (activeStage) {
      case 'parsing':    return 8;
      case 'embedding':  return 18;
      case 'extraction': {
        // Calculate based on batch completion
        const completedBatches = (batchStatuses || []).filter(b => b.status === 'completed').length;
        const totalBatches = 5;
        return 20 + Math.round((completedBatches / totalBatches) * 65);
      }
      case 'excel':      return 92;
      case 'completed':  return 100;
      default:           return 0;
    }
  };

  // Default batch definitions for display
  const defaultBatches = [
    { batch_id: 1, batch_name: 'People & Governance',       sheets: ['Roles_Responsibility', 'Stake_Holder'] },
    { batch_id: 2, batch_name: 'Tech & Infrastructure',     sheets: ['Infrastructure', 'Tool', 'Backup'] },
    { batch_id: 3, batch_name: 'Communications & People Dev', sheets: ['Communication', 'Training'] },
    { batch_id: 4, batch_name: 'Process & Quality',         sheets: ['Quality', 'Configuration', 'Objectives'] },
    { batch_id: 5, batch_name: 'Planning & Constraints',    sheets: ['Assumption_Constraint', 'Deliverable_Milestone'] },
  ];

  const getBatchStatus = (batchId) => {
    if (!batchStatuses || batchStatuses.length === 0) return 'pending';
    const found = batchStatuses.find(b => b.batch_id === batchId);
    return found?.status || 'pending';
  };

  const getBatchDuration = (batchId) => {
    if (!batchStatuses) return null;
    const found = batchStatuses.find(b => b.batch_id === batchId);
    return found?.duration_sec || null;
  };

  const progressPct = getProgressPercentage();

  return (
    <div className="glass-card rounded-2xl p-6 shadow-xl border border-slate-800 mb-8">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Loader2 className="w-5 h-5 text-indigo-400 animate-spin" /> Processing SOW Document...
          </h2>
          <p className="text-xs text-slate-400 mt-1">RAG-powered batched extraction across 5 semantic domains.</p>
        </div>
        <span className="text-xs font-mono text-indigo-400 bg-indigo-500/10 px-3 py-1 rounded-full border border-indigo-500/20">
          {progressPct}% Complete
        </span>
      </div>

      {/* Progress Bar */}
      <div className="w-full bg-slate-900 rounded-full h-2 mb-6 overflow-hidden border border-slate-800">
        <div
          className="bg-gradient-to-r from-indigo-500 via-purple-500 to-emerald-400 h-2 rounded-full transition-all duration-700 ease-out"
          style={{ width: `${progressPct}%` }}
        />
      </div>

      {/* Pipeline Stages */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
        {pipelineStages.map((stage) => {
          const stageStatus = getStageStatus(stage.id);
          const Icon = stage.icon;
          return (
            <div
              key={stage.id}
              className={`p-3 rounded-xl border transition-all ${
                stageStatus === 'active'
                  ? 'bg-indigo-950/50 border-indigo-500/80 shadow-md shadow-indigo-950/40'
                  : stageStatus === 'completed'
                  ? 'bg-slate-900/40 border-emerald-500/40'
                  : 'bg-slate-900/20 border-slate-800/80 opacity-50'
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <div className={`p-1.5 rounded-lg ${
                  stageStatus === 'active'
                    ? 'bg-indigo-600 text-white'
                    : stageStatus === 'completed'
                    ? 'bg-emerald-500/20 text-emerald-400'
                    : 'bg-slate-800 text-slate-500'
                }`}>
                  <Icon className="w-4 h-4" />
                </div>
                {stageStatus === 'completed' && <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />}
                {stageStatus === 'active' && <Loader2 className="w-3.5 h-3.5 text-indigo-400 animate-spin" />}
              </div>
              <h3 className="text-[11px] font-semibold text-white mt-1">{stage.title}</h3>
              <p className="text-[10px] text-slate-400 mt-0.5 leading-tight">{stage.desc}</p>
            </div>
          );
        })}
      </div>

      {/* Batch-Level Detail (shown during extraction stage) */}
      {(activeStage === 'extraction' || getStageStatus('extraction') === 'completed') && (
        <div className="border border-slate-800 rounded-xl overflow-hidden bg-slate-900/40">
          <div className="p-3 bg-slate-900/80 border-b border-slate-800 flex items-center justify-between">
            <div className="flex items-center space-x-2 text-xs font-semibold text-slate-200">
              <Layers className="w-4 h-4 text-indigo-400" />
              <span>Extraction Batches — 5 Semantic Domain Passes</span>
            </div>
            <span className="text-[10px] text-slate-400 font-mono">
              {(batchStatuses || []).filter(b => b.status === 'completed').length} / 5 completed
            </span>
          </div>

          <div className="p-3 space-y-2">
            {defaultBatches.map((batch) => {
              const bStatus = getBatchStatus(batch.batch_id);
              const duration = getBatchDuration(batch.batch_id);

              return (
                <div
                  key={batch.batch_id}
                  className={`flex items-center justify-between p-2.5 rounded-lg border transition-all ${
                    bStatus === 'processing'
                      ? 'bg-indigo-950/40 border-indigo-500/60'
                      : bStatus === 'completed'
                      ? 'bg-slate-900/30 border-emerald-500/30'
                      : bStatus === 'error'
                      ? 'bg-red-950/30 border-red-500/30'
                      : 'bg-slate-900/20 border-slate-800/60 opacity-60'
                  }`}
                >
                  <div className="flex items-center space-x-3 flex-1 min-w-0">
                    <div className={`w-6 h-6 rounded-md flex items-center justify-center text-[10px] font-bold shrink-0 ${
                      bStatus === 'processing'
                        ? 'bg-indigo-600 text-white'
                        : bStatus === 'completed'
                        ? 'bg-emerald-500/20 text-emerald-400'
                        : bStatus === 'error'
                        ? 'bg-red-500/20 text-red-400'
                        : 'bg-slate-800 text-slate-500'
                    }`}>
                      {batch.batch_id}
                    </div>
                    <div className="min-w-0">
                      <h4 className="text-xs font-medium text-slate-200 truncate">{batch.batch_name}</h4>
                      <p className="text-[10px] text-slate-400 truncate">
                        {batch.sheets.join(', ')}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center space-x-2 shrink-0 ml-3">
                    {duration !== null && (
                      <span className="text-[10px] font-mono text-slate-400">{duration}s</span>
                    )}
                    {bStatus === 'processing' && <Loader2 className="w-4 h-4 text-indigo-400 animate-spin" />}
                    {bStatus === 'completed' && <CheckCircle className="w-4 h-4 text-emerald-400" />}
                    {bStatus === 'error' && <span className="text-[10px] text-red-400 font-medium">Error</span>}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
