import React, { useState } from 'react';
import { BarChart3, CheckSquare, Award, ChevronDown, ChevronUp, FileSpreadsheet, Sparkles, Layers } from 'lucide-react';

export default function ProcessingStats({ resultData }) {
  const [showSheets, setShowSheets] = useState(true);
  const metrics = resultData?.metrics || {};
  const sheetDetails = metrics?.sheet_details || [];

  return (
    <div className="glass-card rounded-2xl p-4 sm:p-6 shadow-xl border border-slate-800 light:border-slate-200 mb-6 sm:mb-8 transition-colors">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 sm:gap-0 mb-6">
        <div>
          <h2 className="text-sm sm:text-base font-semibold text-slate-100 light:text-slate-900 flex items-center gap-2">
            <BarChart3 className="w-4 h-4 sm:w-5 sm:h-5 text-emerald-400 light:text-emerald-600" /> Extraction Results & Column Metrics
          </h2>
          <p className="text-xs text-slate-400 light:text-slate-500 mt-0.5">
            Processed via <strong className="text-slate-200 light:text-slate-800">{resultData?.provider_used === 'local' ? 'Local Ollama' : resultData?.provider_used === 'azure' ? 'Azure OpenAI' : 'Cloud Gemini'}</strong> ({resultData?.model_used})
          </p>
        </div>

        <span className="px-3 py-1 bg-emerald-500/10 light:bg-emerald-100 border border-emerald-500/20 light:border-emerald-200 text-emerald-400 light:text-emerald-800 text-xs rounded-full font-medium flex items-center gap-1.5 self-start sm:self-auto">
          <Sparkles className="w-3.5 h-3.5" /> Fill Analysis Ready
        </span>
      </div>

      {/* Top 4 Metrics Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 sm:gap-4 mb-6">
        {/* Card 1: Total Columns Filled */}
        <div className="bg-slate-900/60 light:bg-slate-100/80 border border-slate-800 light:border-slate-200 rounded-xl p-3 sm:p-4">
          <div className="flex items-center justify-between text-slate-400 light:text-slate-600 text-xs mb-1.5 sm:mb-2">
            <span>Columns Filled</span>
            <CheckSquare className="w-4 h-4 text-indigo-400 light:text-indigo-600" />
          </div>
          <div className="text-xl sm:text-2xl font-bold text-slate-100 light:text-slate-900 font-sans">
            {metrics.filled_columns} <span className="text-xs font-normal text-slate-400 light:text-slate-500">/ {metrics.total_columns} cols</span>
          </div>
          <p className="text-[10px] sm:text-[11px] text-slate-400 light:text-slate-500 mt-1">Distinct columns populated</p>
        </div>

        {/* Card 2: Column Fill Rate */}
        <div className="bg-slate-900/60 light:bg-slate-100/80 border border-slate-800 light:border-slate-200 rounded-xl p-3 sm:p-4">
          <div className="flex items-center justify-between text-slate-400 light:text-slate-600 text-xs mb-1.5 sm:mb-2">
            <span>Fill Rate</span>
            <BarChart3 className="w-4 h-4 text-emerald-400 light:text-emerald-600" />
          </div>
          <div className="text-xl sm:text-2xl font-bold text-emerald-400 light:text-emerald-600 font-sans">
            {metrics.overall_fill_rate}%
          </div>
          <div className="w-full bg-slate-800 light:bg-slate-200 h-1.5 rounded-full mt-2 overflow-hidden">
            <div className="bg-emerald-400 light:bg-emerald-600 h-1.5 rounded-full" style={{ width: `${metrics.overall_fill_rate}%` }} />
          </div>
        </div>

        {/* Card 3: LLM Confidence */}
        <div className="bg-slate-900/60 light:bg-slate-100/80 border border-slate-800 light:border-slate-200 rounded-xl p-3 sm:p-4">
          <div className="flex items-center justify-between text-slate-400 light:text-slate-600 text-xs mb-1.5 sm:mb-2">
            <span>Confidence</span>
            <Award className="w-4 h-4 text-purple-400 light:text-purple-600" />
          </div>
          <div className="text-xl sm:text-2xl font-bold text-purple-400 light:text-purple-600 font-sans">
            {metrics.confidence_score}%
          </div>
          <p className="text-[10px] sm:text-[11px] text-slate-400 light:text-slate-500 mt-1">Active sheet column accuracy</p>
        </div>

        {/* Card 4: Active Sheets Count */}
        <div className="bg-slate-900/60 light:bg-slate-100/80 border border-slate-800 light:border-slate-200 rounded-xl p-3 sm:p-4">
          <div className="flex items-center justify-between text-slate-400 light:text-slate-600 text-xs mb-1.5 sm:mb-2">
            <span>Populated Sheets</span>
            <Layers className="w-4 h-4 text-amber-400 light:text-amber-600" />
          </div>
          <div className="text-xl sm:text-2xl font-bold text-amber-400 light:text-amber-600 font-sans">
            {metrics.active_sheets_count} <span className="text-xs font-normal text-slate-400 light:text-slate-500">/ {metrics.total_sheets_count}</span>
          </div>
          <p className="text-[10px] sm:text-[11px] text-slate-400 light:text-slate-500 mt-1">Sheets with extracted rows</p>
        </div>
      </div>

      {/* Sheet-Wise Column Detail Accordion */}
      <div className="border border-slate-800 light:border-slate-200 rounded-xl overflow-hidden bg-slate-900/40 light:bg-slate-50">
        <button
          onClick={() => setShowSheets(!showSheets)}
          className="w-full p-3.5 sm:p-4 flex items-center justify-between bg-slate-900/80 light:bg-slate-100 hover:bg-slate-800/80 light:hover:bg-slate-200 transition-colors text-left"
        >
          <div className="flex items-center space-x-2 text-xs sm:text-sm font-semibold text-slate-200 light:text-slate-800">
            <FileSpreadsheet className="w-4 h-4 text-indigo-400 light:text-indigo-600" />
            <span>Sheet-Wise Column Filling Details ({sheetDetails.length} sheets)</span>
          </div>

          <div className="flex items-center space-x-2 text-xs text-slate-400 light:text-slate-600">
            <span className="hidden sm:inline">{showSheets ? 'Collapse Details' : 'Expand Details'}</span>
            {showSheets ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </div>
        </button>

        {showSheets && (
          <div className="p-3 sm:p-4 border-t border-slate-800 light:border-slate-200 overflow-x-auto">
            <table className="w-full text-xs text-left text-slate-300 light:text-slate-700 min-w-[500px]">
              <thead className="bg-slate-950/80 light:bg-slate-200 text-slate-400 light:text-slate-600 uppercase text-[10px] tracking-wider border-b border-slate-800 light:border-slate-300">
                <tr>
                  <th className="py-2.5 px-3">Excel Sheet Name</th>
                  <th className="py-2.5 px-3 text-center">Extracted Rows</th>
                  <th className="py-2.5 px-3 text-center">Columns Filled / Total</th>
                  <th className="py-2.5 px-3">Column Fill Rate</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 light:divide-slate-200 font-sans">
                {sheetDetails.map((sheet, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/30 light:hover:bg-slate-100 transition-colors">
                    <td className="py-2.5 px-3 font-medium text-slate-200 light:text-slate-800 flex items-center space-x-2">
                      <span className={`w-2 h-2 rounded-full ${sheet.filled_columns > 0 ? 'bg-indigo-400 light:bg-indigo-600' : 'bg-slate-600 light:bg-slate-400'}`} />
                      <span>{sheet.sheet_name}</span>
                    </td>
                    <td className="py-2.5 px-3 text-center font-mono text-slate-300 light:text-slate-700">
                      {sheet.row_count} {sheet.row_count === 1 ? 'row' : 'rows'}
                    </td>
                    <td className="py-2.5 px-3 text-center font-mono font-medium text-slate-200 light:text-slate-800">
                      <span className={sheet.filled_columns > 0 ? 'text-indigo-400 light:text-indigo-600 font-bold' : 'text-slate-500'}>
                        {sheet.filled_columns}
                      </span> / {sheet.total_columns} cols
                    </td>
                    <td className="py-2.5 px-3">
                      <div className="flex items-center space-x-3">
                        <div className="w-24 sm:w-32 bg-slate-950 light:bg-slate-200 h-2 rounded-full overflow-hidden border border-slate-800 light:border-slate-300">
                          <div 
                            className={`h-2 rounded-full ${
                              sheet.fill_percentage >= 80 
                                ? 'bg-emerald-400 light:bg-emerald-600' 
                                : sheet.fill_percentage > 0 
                                ? 'bg-indigo-400 light:bg-indigo-600' 
                                : 'bg-slate-700 light:bg-slate-400'
                            }`}
                            style={{ width: `${sheet.fill_percentage}%` }}
                          />
                        </div>
                        <span className="font-mono text-[11px] text-slate-400 light:text-slate-600 w-10 text-right">
                          {sheet.fill_percentage}%
                        </span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
