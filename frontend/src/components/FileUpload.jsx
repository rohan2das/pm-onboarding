import React, { useState, useRef } from 'react';
import { UploadCloud, FileText, X, AlertCircle, ArrowRight } from 'lucide-react';

export default function FileUpload({ 
  onFileSelect, 
  selectedFile, 
  onClearFile, 
  onStartProcess, 
  onProcess, 
  isProcessing 
}) {
  const [isDragOver, setIsDragOver] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);
  const fileInputRef = useRef(null);

  const handleProcessClick = onStartProcess || onProcess;

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);
  };

  const validateAndSelect = (file) => {
    setErrorMsg(null);
    if (!file) return;

    const allowedExtensions = ['.pdf', '.docx', '.doc'];
    const fileExt = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();

    if (!allowedExtensions.includes(fileExt)) {
      setErrorMsg('Invalid file format. Please upload a PDF (.pdf) or Word (.docx, .doc) document.');
      return;
    }

    onFileSelect(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      validateAndSelect(e.dataTransfer.files[0]);
    }
  };

  const handleFileInputChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      validateAndSelect(e.target.files[0]);
    }
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  return (
    <div className="glass-card rounded-2xl p-4 sm:p-6 shadow-xl border border-slate-800 light:border-slate-200 mb-6 sm:mb-8 transition-colors">
      <h2 className="text-sm sm:text-base font-semibold text-slate-100 light:text-slate-900 mb-3 flex items-center gap-2">
        <UploadCloud className="w-4 h-4 sm:w-5 sm:h-5 text-indigo-400 light:text-indigo-600" /> Upload SOW / Project Document
      </h2>

      {!selectedFile ? (
        <div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-xl p-6 sm:p-8 text-center cursor-pointer transition-all ${
            isDragOver 
              ? 'border-indigo-500 bg-indigo-950/30 light:bg-indigo-50/80 ring-4 ring-indigo-500/10' 
              : 'border-slate-800 light:border-slate-300 hover:border-slate-700 light:hover:border-slate-400 bg-slate-900/40 light:bg-slate-50/60 hover:bg-slate-900/80 light:hover:bg-slate-100'
          }`}
          id="dropzone-container"
        >
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileInputChange}
            accept=".pdf,.docx,.doc"
            className="hidden"
            id="file-input"
          />

          <div className="w-10 h-10 sm:w-12 sm:h-12 rounded-xl bg-indigo-600/10 light:bg-indigo-100 border border-indigo-500/20 light:border-indigo-200 text-indigo-400 light:text-indigo-600 mx-auto flex items-center justify-center mb-3">
            <UploadCloud className="w-5 h-5 sm:w-6 sm:h-6" />
          </div>

          <h3 className="text-xs sm:text-sm font-semibold text-slate-200 light:text-slate-800">
            Drag & Drop document here, or <span className="text-indigo-400 light:text-indigo-600 underline">browse</span>
          </h3>
          <p className="text-[11px] sm:text-xs text-slate-400 light:text-slate-500 mt-1">Supports PDF (.pdf) and Word (.docx, .doc) files up to 25MB</p>
        </div>
      ) : (
        <div className="bg-slate-900/80 light:bg-slate-100 border border-indigo-500/30 light:border-slate-300 rounded-xl p-3.5 sm:p-4 flex items-center justify-between">
          <div className="flex items-center space-x-3 min-w-0">
            <div className="p-2.5 sm:p-3 bg-indigo-600/20 light:bg-indigo-100 rounded-lg text-indigo-400 light:text-indigo-600 border border-indigo-500/30 light:border-indigo-200 shrink-0">
              <FileText className="w-5 h-5 sm:w-6 sm:h-6" />
            </div>
            <div className="min-w-0 flex-1">
              <h4 className="text-xs sm:text-sm font-medium text-slate-100 light:text-slate-900 truncate max-w-xs sm:max-w-md">{selectedFile.name}</h4>
              <p className="text-[11px] sm:text-xs text-slate-400 light:text-slate-500 mt-0.5">{formatFileSize(selectedFile.size)} • Ready for extraction</p>
            </div>
          </div>

          <button
            onClick={onClearFile}
            disabled={isProcessing}
            className="p-2 text-slate-400 light:text-slate-500 hover:text-slate-200 light:hover:text-slate-900 hover:bg-slate-800 light:hover:bg-slate-200 rounded-lg transition-colors shrink-0 min-h-[44px] min-w-[44px] flex items-center justify-center"
            title="Remove file"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      )}

      {errorMsg && (
        <div className="mt-3 p-3 bg-red-950/40 light:bg-red-50 border border-red-500/30 light:border-red-200 rounded-lg flex items-center space-x-2 text-xs text-red-300 light:text-red-700">
          <AlertCircle className="w-4 h-4 shrink-0 text-red-400 light:text-red-600" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Start Extraction Action Button */}
      {selectedFile && !isProcessing && (
        <button
          onClick={handleProcessClick}
          className="mt-4 w-full min-h-[44px] py-3 px-4 bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-medium text-xs sm:text-sm rounded-xl shadow-lg shadow-indigo-600/25 flex items-center justify-center space-x-2 transition-all transform active:scale-[0.99] cursor-pointer"
          id="start-process-btn"
        >
          <span>Start AI Data Extraction</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
