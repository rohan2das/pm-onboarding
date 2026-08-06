import React from 'react';
import { FileText, Bot, FileSpreadsheet, CheckCircle, Loader2, Database, Layers } from 'lucide-react';

export default function ProgressTracker({ activeStage, batchStatuses, provider, modelName }) {
  const pipelineStages = [
    { id: 'parsing',    title: 'Stage 1: Parsing',     desc: 'Extracting PDF/DOCX text & OCR', icon: FileText },
    { id: 'embedding',  title: 'Stage 2: Indexing',    desc: 'Chunking & vector index',      icon: Database },
    { id: 'extraction', title: 'Stage 3: Extraction',  desc: `5-pass RAG via ${provider === 'local' ? (modelName || 'Ollama') : 'Cloud LLM'}`, icon: Bot },
    { id: 'excel',      title: 'Stage 4: Excel',       desc: 'Populating template & metrics', icon: FileSpreadsheet },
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
        const completedBatches = (batchStatuses || []).filter(b => b.status === 'completed').length;
        const totalBatches = 5;
        return 20 + Math.round((completedBatches / totalBatches) * 65);
      }
      case 'excel':      return 92;
      case 'completed':  return 100;
      default:           return 0;
    }
  };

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
    <div className="glass-card rounded-2xl p-4 sm:p-6 shadow-xl border border-slate-800 light:border-slate-200 mb-6 sm:mb-8 transition-colors">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-sm sm:text-base font-semibold text-slate-100 light:text-slate-900 flex items-center gap-2">
            <Loader2 className="w-4 h-4 sm:w-5 sm:h-5 text-indigo-400 light:text-indigo-600 animate-spin" /> Processing Document...
          </h2>
          <p className="text-xs text-slate-400 light:text-slate-500 mt-0.5">RAG-powered batched extraction across 5 semantic domains.</p>
        </div>
        <span className="text-xs font-mono text-indigo-400 light:text-indigo-600 bg-indigo-500/10 light:bg-indigo-50 px-2.5 py-1 rounded-full border border-indigo-500/20 light:border-indigo-200">
          {progressPct}%
        </span>
      </div>

      {/* Progress Bar */}
      <div className="w-full bg-slate-900 light:bg-slate-200 rounded-full h-2 mb-6 overflow-hidden border border-slate-800 light:border-slate-300">
        <div
          className="bg-gradient-to-r from-indigo-500 via-purple-500 to-emerald-400 h-2 rounded-full transition-all duration-700 ease-out"
          style={{ width: `${progressPct}%` }}
        />
      </div>

      {/* Pipeline Stages */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-2.5 sm:gap-3 mb-6">
        {pipelineStages.map((stage) => {
          const stageStatus = getStageStatus(stage.id);
          const Icon = stage.icon;
          return (
            <div
              key={stage.id}
              className={`p-2.5 sm:p-3 rounded-xl border transition-all ${
                stageStatus === 'active'
                  ? 'bg-indigo-950/50 light:bg-indigo-50 border-indigo-500/80 light:border-indigo-500 shadow-md'
                  : stageStatus === 'completed'
                  ? 'bg-slate-900/40 light:bg-slate-100 border-emerald-500/40 light:border-emerald-300'
                  : 'bg-slate-900/20 light:bg-slate-100/50 border-slate-800/80 light:border-slate-200 opacity-50'
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <div className={`p-1.5 rounded-lg ${
                  stageStatus === 'active'
                    ? 'bg-indigo-600 text-white'
                    : stageStatus === 'completed'
                    ? 'bg-emerald-500/20 light:bg-emerald-100 text-emerald-400 light:text-emerald-700'
                    : 'bg-slate-800 light:bg-slate-200 text-slate-500 light:text-slate-600'
                }`}>
                  <Icon className="w-3.5 h-3.5 sm:w-4 sm:h-4" />
                </div>
                {stageStatus === 'completed' && <CheckCircle className="w-3.5 h-3.5 text-emerald-400 light:text-emerald-600" />}
                {stageStatus === 'active' && <Loader2 className="w-3.5 h-3.5 text-indigo-400 light:text-indigo-600 animate-spin" />}
              </div>
              <h3 className="text-[11px] sm:text-xs font-semibold text-slate-100 light:text-slate-900 mt-1">{stage.title}</h3>
              <p className="text-[10px] text-slate-400 light:text-slate-500 mt-0.5 leading-tight">{stage.desc}</p>
            </div>
          );
        })}
      </div>

      {/* Batch-Level Detail */}
      {(activeStage === 'extraction' || getStageStatus('extraction') === 'completed') && (
        <div className="border border-slate-800 light:border-slate-200 rounded-xl overflow-hidden bg-slate-900/40 light:bg-slate-50">
          <div className="p-3 bg-slate-900/80 light:bg-slate-100 border-b border-slate-800 light:border-slate-200 flex items-center justify-between">
            <div className="flex items-center space-x-2 text-xs font-semibold text-slate-200 light:text-slate-800">
              <Layers className="w-4 h-4 text-indigo-400 light:text-indigo-600" />
              <span>5 Semantic Domain Extraction Passes</span>
            </div>
            <span className="text-[10px] text-slate-400 light:text-slate-600 font-mono">
              {(batchStatuses || []).filter(b => b.status === 'completed').length} / 5 completed
            </span>
          </div>

          <div className="p-2.5 sm:p-3 space-y-2">
            {defaultBatches.map((batch) => {
              const bStatus = getBatchStatus(batch.batch_id);
              const duration = getBatchDuration(batch.batch_id);

              return (
                <div
                  key={batch.batch_id}
                  className={`flex items-center justify-between p-2.5 rounded-lg border transition-all ${
                    bStatus === 'processing'
                      ? 'bg-indigo-950/40 light:bg-indigo-50 border-indigo-500/60 light:border-indigo-300'
                      : bStatus === 'completed'
                      ? 'bg-slate-900/30 light:bg-emerald-50/50 border-emerald-500/30 light:border-emerald-200'
                      : bStatus === 'error'
                      ? 'bg-red-950/30 light:bg-red-50 border-red-500/30 light:border-red-200'
                      : 'bg-slate-900/20 light:bg-slate-100/30 border-slate-800/60 light:border-slate-200 opacity-60'
                  }`}
                >
                  <div className="flex items-center space-x-2.5 sm:space-x-3 flex-1 min-w-0">
                    <div className={`w-5 h-5 sm:w-6 sm:h-6 rounded-md flex items-center justify-center text-[10px] font-bold shrink-0 ${
                      bStatus === 'processing'
                        ? 'bg-indigo-600 text-white'
                        : bStatus === 'completed'
                        ? 'bg-emerald-500/20 light:bg-emerald-100 text-emerald-400 light:text-emerald-700'
                        : bStatus === 'error'
                        ? 'bg-red-500/20 light:bg-red-100 text-red-400 light:text-red-700'
                        : 'bg-slate-800 light:bg-slate-200 text-slate-500 light:text-slate-600'
                    }`}>
                      {batch.batch_id}
                    </div>
                    <div className="min-w-0">
                      <h4 className="text-xs font-medium text-slate-200 light:text-slate-800 truncate">{batch.batch_name}</h4>
                      <p className="text-[10px] text-slate-400 light:text-slate-500 truncate">
                        {batch.sheets.join(', ')}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center space-x-2 shrink-0 ml-2">
                    {duration !== null && (
                      <span className="text-[10px] font-mono text-slate-400 light:text-slate-600">{duration}s</span>
                    )}
                    {bStatus === 'processing' && <Loader2 className="w-4 h-4 text-indigo-400 light:text-indigo-600 animate-spin" />}
                    {bStatus === 'completed' && <CheckCircle className="w-4 h-4 text-emerald-400 light:text-emerald-600" />}
                    {bStatus === 'error' && <span className="text-[10px] text-red-400 light:text-red-600 font-medium">Error</span>}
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
