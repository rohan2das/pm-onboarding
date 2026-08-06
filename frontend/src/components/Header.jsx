import React, { useState } from 'react';
import { Sparkles, Server, Key, Lock, Sun, Moon } from 'lucide-react';

export default function Header({ apiConnected, apiKey, setApiKey, authRequired, theme, setTheme }) {
  const [showKeyInput, setShowKeyInput] = useState(false);

  const toggleTheme = () => {
    setTheme(theme === 'dark' ? 'light' : 'dark');
  };

  return (
    <header className="border-b border-slate-800/80 light:border-slate-200 bg-slate-950/80 light:bg-white/80 sticky top-0 z-50 backdrop-blur-md transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 sm:py-0 sm:h-16 flex flex-col sm:flex-row items-center justify-between gap-3 sm:gap-0">
        
        {/* Title & Logo */}
        <div className="flex items-center space-x-3 w-full sm:w-auto justify-between sm:justify-start">
          <div className="flex items-center space-x-3">
            <div className="w-9 h-9 sm:w-10 sm:h-10 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center shadow-lg shadow-indigo-500/20 shrink-0">
              <Sparkles className="w-4 h-4 sm:w-5 sm:h-5 text-white" />
            </div>
            <div>
              <h1 className="font-semibold text-base sm:text-lg text-slate-100 dark:text-white light:text-slate-900 tracking-tight flex items-center gap-1.5 sm:gap-2">
                PM Onboarding AI <span className="text-[10px] sm:text-xs px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 font-mono">v1.0</span>
              </h1>
              <p className="text-[11px] sm:text-xs text-slate-400 light:text-slate-500 hidden sm:block">Automated SOW & Document to Excel Extraction</p>
            </div>
          </div>

          {/* Mobile Theme Toggle Button */}
          <div className="sm:hidden flex items-center gap-2">
            <button
              onClick={toggleTheme}
              className="p-2 rounded-lg bg-slate-900 light:bg-slate-100 border border-slate-800 light:border-slate-200 text-slate-300 light:text-slate-700 hover:text-indigo-400 transition-colors"
              title="Toggle Theme"
            >
              {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-600" />}
            </button>
          </div>
        </div>

        {/* Action Controls & Badges */}
        <div className="flex items-center space-x-2 sm:space-x-3 text-xs w-full sm:w-auto justify-end">
          
          {/* Desktop Theme Switcher */}
          <button
            onClick={toggleTheme}
            className="hidden sm:flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-slate-900 light:bg-slate-100 border border-slate-800 light:border-slate-200 text-slate-300 light:text-slate-700 hover:text-indigo-400 transition-all cursor-pointer"
            title="Toggle Light / Dark Theme"
          >
            {theme === 'dark' ? (
              <>
                <Sun className="w-3.5 h-3.5 text-amber-400" />
                <span>Light</span>
              </>
            ) : (
              <>
                <Moon className="w-3.5 h-3.5 text-indigo-600" />
                <span>Dark</span>
              </>
            )}
          </button>

          {/* API Secret Key Toggle & Popover */}
          <div className="relative">
            <button
              onClick={() => setShowKeyInput(!showKeyInput)}
              className={`flex items-center space-x-1.5 px-2.5 py-1.5 sm:px-3 sm:py-1.5 rounded-lg border text-xs font-medium transition-all ${
                authRequired
                  ? apiKey 
                    ? 'bg-purple-950/40 border-purple-500/50 text-purple-300' 
                    : 'bg-amber-950/40 border-amber-500/60 text-amber-300 animate-pulse'
                  : 'bg-slate-900 light:bg-slate-100 border-slate-800 light:border-slate-200 text-slate-400 light:text-slate-600 hover:text-slate-200'
              }`}
              title="Configure API Bearer Token"
            >
              <Key className="w-3.5 h-3.5" />
              <span>{apiKey ? 'Key Set' : 'API Key'}</span>
              {authRequired && (
                <span className="w-2 h-2 rounded-full bg-amber-400"></span>
              )}
            </button>

            {showKeyInput && (
              <div className="absolute right-0 mt-2 w-72 p-3 bg-slate-900 light:bg-white border border-slate-700 light:border-slate-200 rounded-xl shadow-2xl z-50">
                <div className="flex items-center justify-between mb-2">
                  <label className="text-xs font-semibold text-slate-200 light:text-slate-800 flex items-center gap-1.5">
                    <Lock className="w-3.5 h-3.5 text-indigo-400" /> Bearer API Key
                  </label>
                  <span className="text-[10px] text-slate-400">LocalStorage</span>
                </div>
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="Enter API_SECRET_KEY..."
                  className="w-full bg-slate-950 light:bg-slate-50 border border-slate-700 light:border-slate-300 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 light:text-slate-800 focus:outline-none focus:border-indigo-500 font-mono"
                />
                <p className="text-[10px] text-slate-400 light:text-slate-500 mt-2">
                  Required if <code>API_SECRET_KEY</code> is set in backend <code>.env</code>.
                </p>
              </div>
            )}
          </div>

          {/* Backend Connection Status Badge */}
          <div className="flex items-center space-x-2 px-2.5 py-1.5 sm:px-3 sm:py-1.5 rounded-lg bg-slate-900 light:bg-slate-100 border border-slate-800 light:border-slate-200">
            <Server className={`w-3.5 h-3.5 ${apiConnected ? 'text-emerald-400 animate-pulse' : 'text-amber-400'}`} />
            <span className="text-slate-300 light:text-slate-700">
              {apiConnected ? <span className="text-emerald-400 font-medium">Connected</span> : <span className="text-amber-400 font-medium">Offline</span>}
            </span>
          </div>
        </div>

      </div>
    </header>
  );
}
