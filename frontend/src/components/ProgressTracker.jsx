import React from 'react';
import { FileText, Bot, FileSpreadsheet, CheckCircle, Loader2 } from 'lucide-react';

export default function ProgressTracker({ activeStage, provider, modelName }) {
  const stages = [
    {
      id: 'parsing',
      title: 'Stage 1: Text Extraction',
      desc: 'Parsing PDF/DOCX structure & text lines',
      icon: FileText
    },
    {
      id: 'extraction',
      title: `Stage 2: AI Processing (${provider === 'local' ? (modelName || 'Ollama') : 'Gemini Cloud'})`,
      desc: 'Extracting structured JSON into 12 PM domain schemas',
      icon: Bot
    },
    {
      id: 'excel',
      title: 'Stage 3: Excel Writing',
      desc: 'Populating openpyxl template & computing metrics',
      icon: FileSpreadsheet
    }
  ];

  const getStageStatus = (stageId) => {
    if (activeStage === 'completed') return 'completed';
    if (activeStage === stageId) return 'active';
    
    const stageOrder = ['parsing', 'extraction', 'excel', 'completed'];
    const currentIndex = stageOrder.indexOf(activeStage);
    const stageIndex = stageOrder.indexOf(stageId);
    
    if (stageIndex < currentIndex) return 'completed';
    return 'pending';
  };

  const getProgressPercentage = () => {
    switch (activeStage) {
      case 'parsing': return 25;
      case 'extraction': return 65;
      case 'excel': return 90;
      case 'completed': return 100;
      default: return 0;
    }
  };

  return (
    <div className="glass-card rounded-2xl p-6 shadow-xl border border-slate-800 mb-8 animate-pulse-slow">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Loader2 className="w-5 h-5 text-indigo-400 animate-spin" /> Processing SOW Document...
          </h2>
          <p className="text-xs text-slate-400 mt-1">Please wait while the AI pipeline processes and structures your project data.</p>
        </div>
        <span className="text-xs font-mono text-indigo-400 bg-indigo-500/10 px-3 py-1 rounded-full border border-indigo-500/20">
          {getProgressPercentage()}% Complete
        </span>
      </div>

      {/* Progress Bar Track */}
      <div className="w-full bg-slate-900 rounded-full h-2 mb-6 overflow-hidden border border-slate-800">
        <div 
          className="bg-gradient-to-r from-indigo-500 via-purple-500 to-emerald-400 h-2 rounded-full transition-all duration-500 ease-out"
          style={{ width: `${getProgressPercentage()}%` }}
        />
      </div>

      {/* Stages Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {stages.map((stage) => {
          const status = getStageStatus(stage.id);
          const Icon = stage.icon;

          return (
            <div 
              key={stage.id}
              className={`p-4 rounded-xl border transition-all ${
                status === 'active' 
                  ? 'bg-indigo-950/50 border-indigo-500/80 shadow-md shadow-indigo-950/40' 
                  : status === 'completed'
                  ? 'bg-slate-900/40 border-emerald-500/40'
                  : 'bg-slate-900/20 border-slate-800/80 opacity-60'
              }`}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className={`p-2.5 rounded-lg ${
                    status === 'active' 
                      ? 'bg-indigo-600 text-white animate-bounce' 
                      : status === 'completed'
                      ? 'bg-emerald-500/20 text-emerald-400'
                      : 'bg-slate-800 text-slate-500'
                  }`}>
                    <Icon className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-xs font-semibold text-white">{stage.title}</h3>
                    <p className="text-[11px] text-slate-400 mt-0.5">{stage.desc}</p>
                  </div>
                </div>

                <div>
                  {status === 'completed' && <CheckCircle className="w-4 h-4 text-emerald-400" />}
                  {status === 'active' && <Loader2 className="w-4 h-4 text-indigo-400 animate-spin" />}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
