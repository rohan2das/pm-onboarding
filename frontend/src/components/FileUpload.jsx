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
    <div className="glass-card rounded-2xl p-6 shadow-xl border border-slate-800 mb-8">
      <h2 className="text-base font-semibold text-white mb-3 flex items-center gap-2">
        <UploadCloud className="w-5 h-5 text-indigo-400" /> Upload SOW / Project Document
      </h2>

      {!selectedFile ? (
        <div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
            isDragOver 
              ? 'border-indigo-500 bg-indigo-950/30 ring-4 ring-indigo-500/10' 
              : 'border-slate-800 hover:border-slate-700 bg-slate-900/40 hover:bg-slate-900/80'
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

          <div className="w-12 h-12 rounded-xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 mx-auto flex items-center justify-center mb-3">
            <UploadCloud className="w-6 h-6" />
          </div>

          <h3 className="text-sm font-semibold text-slate-200">
            Drag & Drop your document here, or <span className="text-indigo-400 underline">browse</span>
          </h3>
          <p className="text-xs text-slate-400 mt-1">Supports PDF (.pdf) and Word (.docx, .doc) files up to 25MB</p>
        </div>
      ) : (
        <div className="bg-slate-900/80 border border-indigo-500/30 rounded-xl p-4 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-3 bg-indigo-600/20 rounded-lg text-indigo-400 border border-indigo-500/30">
              <FileText className="w-6 h-6" />
            </div>
            <div>
              <h4 className="text-sm font-medium text-white truncate max-w-md">{selectedFile.name}</h4>
              <p className="text-xs text-slate-400 mt-0.5">{formatFileSize(selectedFile.size)} • Ready for extraction</p>
            </div>
          </div>

          <button
            onClick={onClearFile}
            disabled={isProcessing}
            className="p-2 text-slate-400 hover:text-slate-200 hover:bg-slate-800 rounded-lg transition-colors"
            title="Remove file"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      )}

      {errorMsg && (
        <div className="mt-3 p-3 bg-red-950/40 border border-red-500/30 rounded-lg flex items-center space-x-2 text-xs text-red-300">
          <AlertCircle className="w-4 h-4 shrink-0 text-red-400" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Start Extraction Action Button */}
      {selectedFile && !isProcessing && (
        <button
          onClick={handleProcessClick}
          className="mt-4 w-full py-3 px-4 bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-medium text-sm rounded-xl shadow-lg shadow-indigo-600/25 flex items-center justify-center space-x-2 transition-all transform active:scale-[0.99]"
          id="start-process-btn"
        >
          <span>Start AI Data Extraction</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
