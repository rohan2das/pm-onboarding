import React from 'react';
import { ShieldCheck, Cpu, Code2 } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="border-t border-slate-900 light:border-slate-200 bg-slate-950/80 light:bg-slate-100 py-6 sm:py-8 text-center text-xs text-slate-500 light:text-slate-600 mt-12 transition-colors">
      <div className="max-w-7xl mx-auto px-4 flex flex-col md:flex-row items-center justify-between gap-3 sm:gap-4">
        <div className="flex items-center space-x-2 text-slate-400 light:text-slate-600 text-xs">
          <Code2 className="w-4 h-4 text-indigo-400 light:text-indigo-600" />
          <span>PM Onboarding Automation • Powered by FastAPI & React</span>
        </div>

        <div className="flex items-center space-x-3 text-xs text-slate-400 light:text-slate-600">
          <span className="flex items-center space-x-1">
            <Cpu className="w-3.5 h-3.5 text-emerald-400 light:text-emerald-600" />
            <span>Local Ollama</span>
          </span>
          <span>•</span>
          <span className="flex items-center space-x-1">
            <ShieldCheck className="w-3.5 h-3.5 text-purple-400 light:text-purple-600" />
            <span>Gemini & Azure OpenAI</span>
          </span>
        </div>
      </div>
    </footer>
  );
}
