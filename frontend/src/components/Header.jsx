import React from 'react';
import { Cpu, Sparkles, Server } from 'lucide-react';

export default function Header({ apiConnected }) {
  return (
    <header className="border-b border-slate-800/80 bg-slate-950/80 sticky top-0 z-50 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="font-semibold text-lg text-white font-sans tracking-tight flex items-center gap-2">
              PM Onboarding AI <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 font-mono">v1.0</span>
            </h1>
            <p className="text-xs text-slate-400">Automated SOW & Document to Excel Extraction</p>
          </div>
        </div>

        <div className="flex items-center space-x-3 text-xs">
          <div className="flex items-center space-x-2 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800">
            <Server className={`w-3.5 h-3.5 ${apiConnected ? 'text-emerald-400 animate-pulse' : 'text-amber-400'}`} />
            <span className="text-slate-300">
              Backend: {apiConnected ? <span className="text-emerald-400 font-medium">Connected</span> : <span className="text-amber-400 font-medium">Checking...</span>}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
