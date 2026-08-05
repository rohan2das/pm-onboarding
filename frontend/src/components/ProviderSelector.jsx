import React from 'react';
import { Cpu, Cloud, Zap, Info, CheckCircle2, ShieldCheck, AlertCircle } from 'lucide-react';

export default function ProviderSelector({ 
  provider, 
  setProvider, 
  modelName, 
  setModelName, 
  providersData 
}) {
  const localProvider = providersData?.providers?.find(p => p.id === 'local');
  const cloudProvider = providersData?.providers?.find(p => p.id === 'cloud');
  const azureProvider = providersData?.providers?.find(p => p.id === 'azure');
  
  const ollamaModels = localProvider?.models || [];
  const geminiAvailable = cloudProvider?.available;
  const azureAvailable = azureProvider?.available;

  return (
    <div className="glass-card rounded-2xl p-6 shadow-xl mb-8 border border-slate-800">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Cpu className="w-5 h-5 text-indigo-400" /> Choose AI Extraction Engine
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Select local hardware processing, Google GenAI cloud, or Microsoft Azure OpenAI.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Option 1: Local Ollama */}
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
                <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
                  Local (Ollama)
                  {provider === 'local' && <CheckCircle2 className="w-4 h-4 text-indigo-400" />}
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">Runs on host hardware. 100% private.</p>
              </div>
            </div>
          </div>

          {/* Dynamic Model Dropdown for Local */}
          {provider === 'local' && (
            <div className="mt-4 pt-3 border-t border-slate-800/80" onClick={(e) => e.stopPropagation()}>
              <label className="block text-xs font-medium text-slate-300 mb-1.5 flex items-center justify-between">
                <span>Model:</span>
                <span className="text-[11px] text-indigo-400 font-mono">{ollamaModels.length} detected</span>
              </label>
              
              <select
                value={modelName || ollamaModels[0]?.id || 'llama3.1:8b'}
                onChange={(e) => setModelName(e.target.value)}
                className="w-full bg-slate-900 border border-indigo-500/40 text-slate-200 text-xs rounded-lg p-2 focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                id="ollama-model-select"
              >
                {ollamaModels.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name} ({m.size_gb} GB)
                  </option>
                ))}
              </select>

              {ollamaModels.length > 0 && (
                <div className="mt-2 flex items-center space-x-1.5 text-[11px] text-slate-400 bg-slate-950/60 p-1.5 rounded border border-slate-800">
                  <Info className="w-3 h-3 text-indigo-400 shrink-0" />
                  <span>
                    Est:{' '}
                    <strong className="text-slate-200">
                      {ollamaModels.find(m => m.id === (modelName || ollamaModels[0]?.id))?.est_time || '~10-30s'}
                    </strong>
                  </span>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Option 2: Cloud Gemini */}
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
                <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
                  Google Gemini
                  {provider === 'cloud' && <CheckCircle2 className="w-4 h-4 text-indigo-400" />}
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">Gemini 2.5 Flash model (~3-8s latency).</p>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs">
            <span className="flex items-center space-x-1 text-slate-400">
              <Zap className="w-3.5 h-3.5 text-amber-400" />
              <span>~3-8s/batch</span>
            </span>
            <span className={`px-2 py-0.5 rounded text-[11px] font-medium ${
              geminiAvailable 
                ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' 
                : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
            }`}>
              {geminiAvailable ? 'API Key Active' : 'Key Configured'}
            </span>
          </div>
        </div>

        {/* Option 3: Microsoft Azure OpenAI */}
        <div 
          onClick={() => setProvider('azure')}
          className={`cursor-pointer rounded-xl p-4 border transition-all ${
            provider === 'azure' 
              ? 'bg-purple-950/40 border-purple-500/80 ring-1 ring-purple-500/50 shadow-lg shadow-purple-950/50' 
              : 'bg-slate-900/50 border-slate-800 hover:border-slate-700'
          }`}
          id="provider-azure-btn"
        >
          <div className="flex items-start justify-between">
            <div className="flex items-center space-x-3">
              <div className={`p-2.5 rounded-lg ${provider === 'azure' ? 'bg-purple-600 text-white' : 'bg-slate-800 text-slate-400'}`}>
                <ShieldCheck className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
                  Azure OpenAI
                  {provider === 'azure' && <CheckCircle2 className="w-4 h-4 text-purple-400" />}
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">Enterprise Microsoft GPT-4o / GPT-4o-mini.</p>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs">
            <span className="flex items-center space-x-1 text-slate-400">
              <Zap className="w-3.5 h-3.5 text-purple-400" />
              <span>High Speed</span>
            </span>
            <span className={`px-2 py-0.5 rounded text-[11px] font-medium flex items-center gap-1 ${
              azureAvailable 
                ? 'bg-purple-500/10 text-purple-300 border border-purple-500/20' 
                : 'bg-slate-800 text-slate-400 border border-slate-700'
            }`}>
              {azureAvailable ? (
                <>Active</>
              ) : (
                <><AlertCircle className="w-3 h-3 text-amber-400" /> Keys Pending (.env)</>
              )}
            </span>
          </div>

          {!azureAvailable && provider === 'azure' && (
            <div className="mt-2.5 text-[11px] text-amber-300 bg-amber-950/40 p-2 rounded border border-amber-800/50">
              Plug & Play Mode: Add <code>AZURE_OPENAI_API_KEY</code> & <code>AZURE_OPENAI_ENDPOINT</code> in <code>backend/.env</code> to activate.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
