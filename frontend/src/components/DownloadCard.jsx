import React from 'react';
import { Download, FileSpreadsheet, RotateCcw, CheckCircle2 } from 'lucide-react';

export default function DownloadCard({ resultData, onReset }) {
  const handleDownload = () => {
    if (!resultData?.download_url) return;
    
    // Construct full download URL (using backend origin or Vite proxy)
    const downloadUrl = resultData.download_url;
    const a = document.createElement('a');
    a.href = downloadUrl;
    a.download = resultData.output_filename || 'processed_onboarding.xlsx';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  return (
    <div className="glass-card rounded-2xl p-6 shadow-2xl border border-indigo-500/40 bg-gradient-to-b from-indigo-950/30 to-slate-900/90 mb-8">
      <div className="flex flex-col md:flex-row items-center justify-between gap-6">
        <div className="flex items-center space-x-4">
          <div className="w-14 h-14 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 flex items-center justify-center shrink-0 shadow-lg shadow-emerald-500/10">
            <FileSpreadsheet className="w-7 h-7" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-semibold text-white">Your Excel Template is Ready!</h3>
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            </div>
            <p className="text-xs text-slate-300 mt-1 font-mono break-all">
              {resultData?.output_filename}
            </p>
            <p className="text-[11px] text-slate-400 mt-0.5">
              Prefilled across 12 sheets • Download and open in Microsoft Excel or Google Sheets.
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-3 w-full md:w-auto">
          <button
            onClick={onReset}
            className="px-4 py-3 bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 rounded-xl text-xs font-medium flex items-center space-x-2 transition-colors"
          >
            <RotateCcw className="w-4 h-4" />
            <span>Process Another Document</span>
          </button>

          <button
            onClick={handleDownload}
            className="flex-1 md:flex-initial px-6 py-3 bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/25 flex items-center justify-center space-x-2 transition-all transform active:scale-95"
            id="download-excel-btn"
          >
            <Download className="w-4 h-4" />
            <span>Download Prefilled Excel (.xlsx)</span>
          </button>
        </div>
      </div>
    </div>
  );
}
