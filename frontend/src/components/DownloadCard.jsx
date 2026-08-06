import React from 'react';
import { Download, FileSpreadsheet, RotateCcw, CheckCircle2 } from 'lucide-react';

export default function DownloadCard({ resultData, onReset, apiKey }) {
  const handleDownload = async () => {
    if (!resultData?.download_url) return;
    
    const downloadUrl = resultData.download_url;
    const headers = apiKey ? { Authorization: `Bearer ${apiKey}` } : {};

    try {
      const res = await fetch(downloadUrl, { headers });
      if (!res.ok) {
        throw new Error(`Download failed with status ${res.status}`);
      }
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = resultData.output_filename || 'processed_onboarding.xlsx';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Download error:', err);
      window.open(downloadUrl, '_blank');
    }
  };

  return (
    <div className="glass-card rounded-2xl p-4 sm:p-6 shadow-2xl border border-indigo-500/40 light:border-indigo-300 bg-gradient-to-b from-indigo-950/30 to-slate-900/90 light:from-indigo-50/80 light:to-white mb-6 sm:mb-8 transition-colors">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 sm:gap-6">
        <div className="flex items-center space-x-3 sm:space-x-4">
          <div className="w-12 h-12 sm:w-14 sm:h-14 rounded-2xl bg-emerald-500/10 light:bg-emerald-100 border border-emerald-500/30 light:border-emerald-200 text-emerald-400 light:text-emerald-600 flex items-center justify-center shrink-0 shadow-lg shadow-emerald-500/10">
            <FileSpreadsheet className="w-6 h-6 sm:w-7 sm:h-7" />
          </div>
          <div>
            <div className="flex items-center gap-1.5 sm:gap-2">
              <h3 className="text-sm sm:text-base font-semibold text-slate-100 light:text-slate-900">Your Excel Template is Ready!</h3>
              <CheckCircle2 className="w-4 h-4 text-emerald-400 light:text-emerald-600" />
            </div>
            <p className="text-xs text-slate-300 light:text-slate-700 mt-0.5 font-mono break-all max-w-xs sm:max-w-md">
              {resultData?.output_filename}
            </p>
            <p className="text-[11px] text-slate-400 light:text-slate-500 mt-0.5">
              Prefilled across 12 sheets • Open in Microsoft Excel or Google Sheets.
            </p>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row items-center space-y-2 sm:space-y-0 sm:space-x-3 w-full sm:w-auto">
          <button
            onClick={onReset}
            className="w-full sm:w-auto px-4 py-3 min-h-[44px] bg-slate-900 light:bg-slate-100 hover:bg-slate-800 light:hover:bg-slate-200 border border-slate-700 light:border-slate-300 text-slate-300 light:text-slate-700 rounded-xl text-xs font-medium flex items-center justify-center space-x-2 transition-colors cursor-pointer"
          >
            <RotateCcw className="w-4 h-4" />
            <span>Process Another Document</span>
          </button>

          <button
            onClick={handleDownload}
            className="w-full sm:w-auto px-6 py-3 min-h-[44px] bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-slate-950 font-semibold text-xs sm:text-sm rounded-xl shadow-lg shadow-emerald-500/25 flex items-center justify-center space-x-2 transition-all transform active:scale-95 cursor-pointer"
            id="download-excel-btn"
          >
            <Download className="w-4 h-4" />
            <span>Download Excel (.xlsx)</span>
          </button>
        </div>
      </div>
    </div>
  );
}
