import React, { useState, useEffect, useRef } from 'react';
import Header from './components/Header';
import ProviderSelector from './components/ProviderSelector';
import FileUpload from './components/FileUpload';
import ProgressTracker from './components/ProgressTracker';
import ProcessingStats from './components/ProcessingStats';
import DownloadCard from './components/DownloadCard';
import Footer from './components/Footer';
import { AlertTriangle, Key } from 'lucide-react';

export default function App() {
  const [theme, setTheme] = useState(() => localStorage.getItem('app_theme') || 'dark');
  const [apiConnected, setApiConnected] = useState(false);
  const [authRequired, setAuthRequired] = useState(false);
  const [apiKey, setApiKey] = useState(import.meta.env.VITE_API_SECRET_KEY || localStorage.getItem('api_secret_key') || '');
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

  // Synchronize theme attribute on html tag
  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'light') {
      root.classList.remove('dark');
      root.classList.add('light');
    } else {
      root.classList.remove('light');
      root.classList.add('dark');
    }
    localStorage.setItem('app_theme', theme);
  }, [theme]);

  const handleApiKeyChange = (key) => {
    setApiKey(key);
    localStorage.setItem('api_secret_key', key);
  };

  const getHeaders = () => {
    return apiKey ? { Authorization: `Bearer ${apiKey}` } : {};
  };

  // Fetch backend providers on mount or when apiKey changes
  const fetchProviders = async () => {
    try {
      const res = await fetch('/api/providers', {
        headers: getHeaders()
      });
      
      if (res.status === 401) {
        setAuthRequired(true);
        setApiConnected(false);
        setProcessError('Authentication Required (401): Backend API Secret Key is active. Please click "API Key" in header and enter your Bearer token.');
        return;
      }

      if (res.ok) {
        const data = await res.json();
        setProvidersData(data);
        setApiConnected(true);
        setAuthRequired(false);
        setProcessError(null);
        const local = data.providers?.find(p => p.id === 'local');
        if (local?.models?.length > 0 && !modelName) {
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
  }, [apiKey]);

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

    const streamUrl = apiKey ? `/api/process-stream?token=${encodeURIComponent(apiKey)}` : '/api/process-stream';

    const abortController = new AbortController();
    abortControllerRef.current = abortController;

    try {
      const response = await fetch(streamUrl, {
        method: 'POST',
        headers: getHeaders(),
        body: formData,
        signal: abortController.signal,
      });

      if (response.status === 401) {
        setAuthRequired(true);
        throw new Error('Authentication Failed (401): Invalid or missing Bearer token. Enter valid API Key in header.');
      }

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

        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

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
        console.error('Stream error:', err);
        setProcessError(err.message || 'Stream interrupted during document processing.');
        setIsProcessing(false);
      }
    }
  };

  const handleSSEEvent = (eventType, data) => {
    switch (eventType) {
      case 'ping':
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
    <div className={`${theme} min-h-screen bg-slate-950 light:bg-slate-50 text-slate-100 light:text-slate-900 flex flex-col font-sans selection:bg-indigo-500 selection:text-white transition-colors duration-300`}>
      {/* Background Gradient Orbs */}
      <div className="fixed top-0 left-1/4 w-96 h-96 bg-indigo-600/10 light:bg-indigo-500/5 rounded-full blur-3xl pointer-events-none" />
      <div className="fixed bottom-0 right-1/4 w-96 h-96 bg-purple-600/10 light:bg-purple-500/5 rounded-full blur-3xl pointer-events-none" />

      <Header
        apiConnected={apiConnected}
        apiKey={apiKey}
        setApiKey={handleApiKeyChange}
        authRequired={authRequired}
        theme={theme}
        setTheme={setTheme}
      />

      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8 relative z-10">
        {authRequired && (
          <div className="mb-6 p-4 rounded-xl bg-purple-950/60 light:bg-purple-50 border border-purple-500/50 light:border-purple-200 text-purple-200 light:text-purple-900 text-xs flex items-center justify-between gap-3 shadow-lg">
            <div className="flex items-center gap-3">
              <Key className="w-5 h-5 shrink-0 text-purple-400 light:text-purple-600" />
              <div>
                <strong>Authentication Required (401):</strong> Backend <code>API_SECRET_KEY</code> is active.
                Enter your secret key in the top-right header input to authorize frontend requests.
              </div>
            </div>
          </div>
        )}

        {!apiConnected && !authRequired && (
          <div className="mb-6 p-4 rounded-xl bg-amber-500/10 light:bg-amber-50 border border-amber-500/20 light:border-amber-200 text-amber-300 light:text-amber-800 text-xs flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 shrink-0 text-amber-400 light:text-amber-600" />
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
          <div className="mb-8 p-4 rounded-2xl bg-red-950/40 light:bg-red-50 border border-red-500/50 light:border-red-200 text-red-300 light:text-red-800 text-xs flex items-start gap-3 shadow-lg">
            <AlertTriangle className="w-5 h-5 shrink-0 text-red-400 light:text-red-600 mt-0.5" />
            <div className="flex-1">
              <strong className="text-red-200 light:text-red-900 font-semibold block mb-0.5">Processing Alert</strong>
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
              apiKey={apiKey}
            />
            <ProcessingStats resultData={resultData} />
          </>
        )}
      </main>

      <Footer />
    </div>
  );
}
