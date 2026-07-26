import React from 'react';
import { Cpu, Cloud, Zap, Shield, Info, CheckCircle2 } from 'lucide-react';

export default function ProviderSelector({ 
  provider, 
  setProvider, 
  modelName, 
  setModelName, 
  providersData 
}) {
  const localProvider = providersData?.providers?.find(p => p.id === 'local');
  const cloudProvider = providersData?.providers?.find(p => p.id === 'cloud');
  
  const ollamaModels = localProvider?.models || [];
  const geminiAvailable = cloudProvider?.available;

  return (
    <div className="glass-card rounded-2xl p-6 shadow-xl mb-8 border border-slate-800">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Cpu className="w-5 h-5 text-indigo-400" /> Choose AI Extraction Engine
          </h2>
          <p className="text-xs text-slate-400 mt-1">Select local hardware processing or cloud API for document structured data extraction.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Local Ollama Option */}
        <div 
          onClick={() => setProvider('local')}
          className={`cursor-pointer rounded-xl p-4 border transition-all ${
            provider === 'local' 
              ? 'bg-indigo-950/40 border-indigo-500/80 ring-1 ring-indigo-500/50 shadow-lg shadow-indigo-950/50' 
              : 'bg-slate-900/50 border-slate-800 hover:border-slate-700'
          }`}
          id="provider-local-btn"
        >
          <div className="flex items-start justify-between">
            <div className="flex items-center space-x-3">
              <div className={`p-2.5 rounded-lg ${provider === 'local' ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-400'}`}>
                <Cpu className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                  Local LLM (Ollama)
                  {provider === 'local' && <CheckCircle2 className="w-4 h-4 text-indigo-400" />}
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">Runs on your local machine. 100% private & offline capable.</p>
              </div>
            </div>
          </div>

          {/* Dynamic Model Dropdown for Local */}
          {provider === 'local' && (
            <div className="mt-4 pt-3 border-t border-slate-800/80" onClick={(e) => e.stopPropagation()}>
              <label className="block text-xs font-medium text-slate-300 mb-1.5 flex items-center justify-between">
                <span>Select Installed Local Model:</span>
                <span className="text-[11px] text-indigo-400 font-mono">{ollamaModels.length} model(s) detected</span>
              </label>
              
              <select
                value={modelName || ollamaModels[0]?.id || 'llama3.1:8b'}
                onChange={(e) => setModelName(e.target.value)}
                className="w-full bg-slate-900 border border-indigo-500/40 text-slate-200 text-xs rounded-lg p-2.5 focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                id="ollama-model-select"
              >
                {ollamaModels.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name} ({m.size_gb} GB) — {m.speed} [{m.est_time}]
                  </option>
                ))}
              </select>

              {/* Speed & Compute Cost Hint Badge */}
              {ollamaModels.length > 0 && (
                <div className="mt-2.5 flex items-center space-x-2 text-[11px] text-slate-400 bg-slate-950/60 p-2 rounded-lg border border-slate-800">
                  <Info className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                  <span>
                    Est. processing delay:{' '}
                    <strong className="text-slate-200">
                      {ollamaModels.find(m => m.id === (modelName || ollamaModels[0]?.id))?.est_time || '~10-30s'}
                    </strong>
                    {' '}• Hardware load:{' '}
                    <span className={`font-semibold ${
                      ollamaModels.find(m => m.id === (modelName || ollamaModels[0]?.id))?.badge_color === 'red' 
                        ? 'text-red-400' 
                        : ollamaModels.find(m => m.id === (modelName || ollamaModels[0]?.id))?.badge_color === 'yellow'
                        ? 'text-amber-400'
                        : 'text-emerald-400'
                    }`}>
                      {ollamaModels.find(m => m.id === (modelName || ollamaModels[0]?.id))?.speed || 'Fast'}
                    </span>
                  </span>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Cloud Gemini Option */}
        <div 
          onClick={() => setProvider('cloud')}
          className={`cursor-pointer rounded-xl p-4 border transition-all ${
            provider === 'cloud' 
              ? 'bg-indigo-950/40 border-indigo-500/80 ring-1 ring-indigo-500/50 shadow-lg shadow-indigo-950/50' 
              : 'bg-slate-900/50 border-slate-800 hover:border-slate-700'
          }`}
          id="provider-cloud-btn"
        >
          <div className="flex items-start justify-between">
            <div className="flex items-center space-x-3">
              <div className={`p-2.5 rounded-lg ${provider === 'cloud' ? 'bg-indigo-600 text-white' : 'bg-slate-800 text-slate-400'}`}>
                <Cloud className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                  Cloud API (Google Gemini 2.5 Flash)
                  {provider === 'cloud' && <CheckCircle2 className="w-4 h-4 text-indigo-400" />}
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">High accuracy Google GenAI cloud model with ultra-fast latency (~3-8s).</p>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs">
            <span className="flex items-center space-x-1.5 text-slate-400">
              <Zap className="w-3.5 h-3.5 text-amber-400" />
              <span>Speed: <strong className="text-emerald-400">Ultra Fast (~3-8s)</strong></span>
            </span>
            <span className={`px-2 py-0.5 rounded text-[11px] font-medium ${geminiAvailable ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'}`}>
              {geminiAvailable ? 'API Key Active' : 'API Key Configured'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
