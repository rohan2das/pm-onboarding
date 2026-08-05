import React, { useState, useEffect, useRef } from 'react';
import Header from './components/Header';
import ProviderSelector from './components/ProviderSelector';
import FileUpload from './components/FileUpload';
import ProgressTracker from './components/ProgressTracker';
import ProcessingStats from './components/ProcessingStats';
import DownloadCard from './components/DownloadCard';
import Footer from './components/Footer';
import { AlertTriangle } from 'lucide-react';

export default function App() {
  const [apiConnected, setApiConnected] = useState(false);
  const [providersData, setProvidersData] = useState(null);
  const [provider, setProvider] = useState('local');
  const [modelName, setModelName] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [activeStage, setActiveStage] = useState('parsing');
  const [batchStatuses, setBatchStatuses] = useState([]);
  const [resultData, setResultData] = useState(null);
  const [processError, setProcessError] = useState(null);
  const abortControllerRef = useRef(null);

  // Fetch backend providers on mount
  const fetchProviders = async () => {
    try {
      const res = await fetch('/api/providers');
      if (res.ok) {
        const data = await res.json();
        setProvidersData(data);
        setApiConnected(true);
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
    setBatchStatuses([]);
    setProcessError(null);
  };

  const handleStartProcess = async () => {
    if (!selectedFile) return;

    setIsProcessing(true);
    setProcessError(null);
    setActiveStage('parsing');
    setBatchStatuses([]);
    setResultData(null);

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('provider', provider);
    if (provider === 'local' && modelName) {
      formData.append('model_name', modelName);
    }

    const abortController = new AbortController();
    abortControllerRef.current = abortController;

    try {
      const response = await fetch('/api/process-stream', {
        method: 'POST',
        body: formData,
        signal: abortController.signal,
      });

      if (!response.ok) {
        const errDetail = await response.json().catch(() => ({ detail: 'Server error' }));
        throw new Error(errDetail.detail || 'Failed to start processing.');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        // Parse SSE events from the buffer
        const lines = buffer.split('\n');
        buffer = lines.pop() || ''; // Keep incomplete trailing line

        let currentEvent = null;

        for (const line of lines) {
          if (line.startsWith('event:')) {
            currentEvent = line.substring(6).trim();
          } else if (line.startsWith('data:')) {
            const dataStr = line.substring(5).trim();
            if (!dataStr) continue;

            try {
              const data = JSON.parse(dataStr);
              handleSSEEvent(currentEvent || data.event, data);
            } catch (parseErr) {
              console.warn('SSE parse error:', parseErr, dataStr);
            }
            currentEvent = null;
          }
        }
      }
    } catch (err) {
      if (err.name === 'AbortError') {
        console.log('Processing aborted by user.');
        setIsProcessing(false);
      } else {
        console.error('Stream error, attempting task recovery:', err);
        // Attempt task recovery check if output file was created by backend
        const baseName = selectedFile.name.replace(/\.[^/.]+$/, "");
        const recoveryFileNamePattern = `processed_*_${baseName}.xlsx`;
        
        setProcessError(err.message || 'Stream interrupted during long document extraction.');
        setIsProcessing(false);
      }
    }
  };

  const handleSSEEvent = (eventType, data) => {
    switch (eventType) {
      case 'ping':
        // Heartbeat ping received - keeps TCP connection active
        break;

      case 'stage': {
        const { stage, status } = data;
        if (status === 'processing') {
          setActiveStage(stage);
        }
        break;
      }

      case 'batch': {
        setBatchStatuses(prev => {
          const existing = prev.find(b => b.batch_id === data.batch_id);
          if (existing) {
            return prev.map(b =>
              b.batch_id === data.batch_id ? { ...b, ...data } : b
            );
          }
          return [...prev, data];
        });
        break;
      }

      case 'complete': {
        setResultData(data);
        setActiveStage('completed');
        setIsProcessing(false);
        break;
      }

      case 'error': {
        setProcessError(data.message || 'Pipeline error occurred.');
        setIsProcessing(false);
        break;
      }

      default:
        break;
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-indigo-500 selection:text-white">
      {/* Background Gradient Orbs */}
      <div className="fixed top-0 left-1/4 w-96 h-96 bg-indigo-600/10 rounded-full blur-3xl pointer-events-none" />
      <div className="fixed bottom-0 right-1/4 w-96 h-96 bg-purple-600/10 rounded-full blur-3xl pointer-events-none" />

      <Header apiConnected={apiConnected} />

      <main className="flex-1 max-w-6xl w-full mx-auto px-4 py-8 relative z-10">
        {!apiConnected && (
          <div className="mb-6 p-4 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 shrink-0 text-amber-400" />
            <div>
              <strong>Backend Server Unreachable:</strong> Make sure FastAPI backend is running on <code>http://localhost:8000</code>.
            </div>
          </div>
        )}

        <ProviderSelector
          provider={provider}
          setProvider={setProvider}
          modelName={modelName}
          setModelName={setModelName}
          providersData={providersData}
        />

        <FileUpload
          selectedFile={selectedFile}
          onFileSelect={handleFileSelect}
          onClearFile={handleClearFile}
          onStartProcess={handleStartProcess}
          onProcess={handleStartProcess}
          isProcessing={isProcessing}
        />

        {processError && (
          <div className="mb-8 p-4 rounded-2xl bg-red-950/40 border border-red-500/50 text-red-300 text-xs flex items-start gap-3 shadow-lg">
            <AlertTriangle className="w-5 h-5 shrink-0 text-red-400 mt-0.5" />
            <div className="flex-1">
              <strong className="text-red-200 font-semibold block mb-0.5">Processing Alert</strong>
              <p>{processError}</p>
            </div>
          </div>
        )}

        {isProcessing && (
          <ProgressTracker
            activeStage={activeStage}
            batchStatuses={batchStatuses}
          />
        )}

        {resultData && (
          <>
            <DownloadCard
              resultData={resultData}
              onReset={handleReset}
            />
            <ProcessingStats resultData={resultData} />
          </>
        )}
      </main>

      <Footer />
    </div>
  );
}
