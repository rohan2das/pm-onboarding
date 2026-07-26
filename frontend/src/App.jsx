import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import ProviderSelector from './components/ProviderSelector';
import FileUpload from './components/FileUpload';
import ProgressTracker from './components/ProgressTracker';
import ProcessingStats from './components/ProcessingStats';
import DownloadCard from './components/DownloadCard';
import Footer from './components/Footer';
import { AlertTriangle, RefreshCw } from 'lucide-react';

export default function App() {
  const [apiConnected, setApiConnected] = useState(false);
  const [providersData, setProvidersData] = useState(null);
  const [provider, setProvider] = useState('local');
  const [modelName, setModelName] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [activeStage, setActiveStage] = useState('parsing'); // parsing | extraction | excel | completed
  const [resultData, setResultData] = useState(null);
  const [processError, setProcessError] = useState(null);

  // Fetch backend providers on mount
  const fetchProviders = async () => {
    try {
      const res = await fetch('/api/providers');
      if (res.ok) {
        const data = await res.json();
        setProvidersData(data);
        setApiConnected(true);

        // Set default model name if local provider has models
        const local = data.providers?.find(p => p.id === 'local');
        if (local?.models?.length > 0) {
          setModelName(local.models[0].id);
        }
      } else {
        setApiConnected(false);
      }
    } catch (err) {
      console.warn('Backend API not reachable yet:', err);
      setApiConnected(false);
    }
  };

  useEffect(() => {
    fetchProviders();
  }, []);

  const handleFileSelect = (file) => {
    setSelectedFile(file);
    setResultData(null);
    setProcessError(null);
  };

  const handleClearFile = () => {
    setSelectedFile(null);
    setResultData(null);
    setProcessError(null);
  };

  const handleReset = () => {
    setSelectedFile(null);
    setResultData(null);
    setIsProcessing(false);
    setActiveStage('parsing');
    setProcessError(null);
  };

  const handleStartProcess = async () => {
    if (!selectedFile) return;

    setIsProcessing(true);
    setProcessError(null);
    setActiveStage('parsing');

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('provider', provider);
    if (provider === 'local' && modelName) {
      formData.append('model_name', modelName);
    }

    // Simulate stage progress transitions visually
    const stage1Timer = setTimeout(() => {
      setActiveStage('extraction');
    }, 1200);

    try {
      const response = await fetch('/api/process', {
        method: 'POST',
        body: formData,
      });

      clearTimeout(stage1Timer);
      setActiveStage('excel');

      if (!response.ok) {
        const errDetail = await response.json().catch(() => ({ detail: 'Extraction pipeline error' }));
        throw new Error(errDetail.detail || 'Failed to process document.');
      }

      const data = await response.json();
      
      // Brief delay to show Excel stage completed
      setTimeout(() => {
        setResultData(data);
        setActiveStage('completed');
        setIsProcessing(false);
      }, 800);

    } catch (err) {
      console.error('Process error:', err);
      clearTimeout(stage1Timer);
      setProcessError(err.message || 'An unexpected error occurred during document processing.');
      setIsProcessing(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100 font-sans">
      <Header apiConnected={apiConnected} />

      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 lg:px-8 pt-8 pb-12">
        {/* Intro Hero Banner */}
        <div className="text-center max-w-2xl mx-auto mb-8">
          <h2 className="text-3xl font-extrabold tracking-tight text-white font-sans sm:text-4xl bg-gradient-to-r from-white via-slate-200 to-indigo-300 bg-clip-text text-transparent">
            AI-Powered PM Onboarding
          </h2>
          <p className="mt-3 text-sm text-slate-400">
            Upload your Project SOW or Brief. Our AI automatically extracts roles, infrastructure, SLAs, milestones, and 12 core project domains directly into your pre-formatted Excel template.
          </p>
        </div>

        {/* 1. LLM Engine Selector */}
        <ProviderSelector
          provider={provider}
          setProvider={setProvider}
          modelName={modelName}
          setModelName={setModelName}
          providersData={providersData}
        />

        {/* 2. File Upload Container */}
        {!isProcessing && !resultData && (
          <FileUpload
            onFileSelect={handleFileSelect}
            selectedFile={selectedFile}
            onClearFile={handleClearFile}
            onProcess={handleStartProcess}
            isProcessing={isProcessing}
          />
        )}

        {/* Error Alert Box */}
        {processError && (
          <div className="mb-8 p-4 bg-red-950/60 border border-red-500/40 rounded-xl flex items-start space-x-3 text-red-200 text-sm shadow-xl">
            <AlertTriangle className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
            <div className="flex-1">
              <h4 className="font-semibold text-red-300">Processing Error</h4>
              <p className="mt-0.5 text-xs text-red-200/90">{processError}</p>
            </div>
            <button
              onClick={() => setProcessError(null)}
              className="text-xs underline text-red-300 hover:text-white"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* 3. Progress Tracker during execution */}
        {isProcessing && (
          <ProgressTracker
            activeStage={activeStage}
            provider={provider}
            modelName={modelName}
          />
        )}

        {/* 4. Results & Download after completion */}
        {resultData && !isProcessing && (
          <>
            <DownloadCard resultData={resultData} onReset={handleReset} />
            <ProcessingStats resultData={resultData} />
          </>
        )}
      </main>

      <Footer />
    </div>
  );
}
