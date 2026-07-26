import React from 'react';
import { ShieldCheck, Cpu, Code2 } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="border-t border-slate-900 bg-slate-950/80 py-8 text-center text-xs text-slate-500 mt-12">
      <div className="max-w-7xl mx-auto px-4 flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex items-center space-x-2 text-slate-400">
          <Code2 className="w-4 h-4 text-indigo-400" />
          <span>PM Onboarding Automation • Powered by FastAPI & React</span>
        </div>

        <div className="flex items-center space-x-4">
          <span className="flex items-center space-x-1 text-slate-400">
            <Cpu className="w-3.5 h-3.5 text-emerald-400" />
            <span>Local Ollama</span>
          </span>
          <span>•</span>
          <span className="flex items-center space-x-1 text-slate-400">
            <ShieldCheck className="w-3.5 h-3.5 text-purple-400" />
            <span>Google Gemini Flash</span>
          </span>
        </div>
      </div>
    </footer>
  );
}
