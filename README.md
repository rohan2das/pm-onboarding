# 🚀 AI-Powered Project Management Onboarding Automation

An end-to-end intelligent document processing application that parses Project SOWs, Briefs, and Contracts (`.pdf`, `.docx`), chunks and indexes text using **RAG Vector Search** (ChromaDB + `nomic-embed-text`), extracts structured data across **12 core Project Management domains in 5 semantic passes**, and automatically populates a master Excel onboarding template with column-level completion metrics.

---

## 🛠️ Tech Stack

* **Backend**: FastAPI, Python 3.10+, RAG (ChromaDB + `nomic-embed-text` / SentenceTransformers), PyMuPDF (`fitz`), python-docx, openpyxl, OpenAI SDK (Azure OpenAI), Google GenAI SDK, Ollama SDK, Pydantic Settings, SSE-Starlette.
* **Frontend**: React 18, Vite, TailwindCSS, Lucide Icons, Fetch ReadableStream (SSE Client).

---

## 🌟 Key Features

* **RAG-Powered 5-Pass Batched Extraction**:
  - Eliminates LLM hallucination on 30+ page SOW documents by splitting extraction into 5 semantic batches (People & Governance, Tech & Infrastructure, Communications, Quality & Process, Planning & Constraints).
  - Retrieves only relevant document chunks per batch from ChromaDB vector store.
* **Plug-and-Play Multi-LLM Provider Engine**:
  * **Local LLM (Ollama)**: 100% private processing with dynamic installed model selection (`llama3.1:8b`, etc.) and hardware latency hints.
  * **Cloud API (Google Gemini 2.5 Flash)**: High-speed, high-accuracy cloud extraction with automatic `settings.GEMINI_API_KEY` resolution.
  * **Enterprise Cloud (Microsoft Azure OpenAI)**: Plug-and-play Azure OpenAI integration (`gpt-4o`, `gpt-4o-mini`) using structured Pydantic output parsing.
* **Dual Dark / Light Theme System**:
  - Seamless Dark/Light mode theme switcher toggle in the top header with `localStorage` persistence and responsive glassmorphism styling.
* **Mobile-First Responsive Design**:
  - Optimized layout, fluid typography, overflow prevention, and 44px+ touch targets across mobile, tablet, and desktop viewports.
* **Resilient SSE Streaming with Heartbeats**:
  - Server-Sent Events push live progress updates to the UI.
  - Includes a 5-second SSE heartbeat ping mechanism to prevent Vite proxy and browser TCP timeouts during long document extraction passes.
* **Security & Production Guardrails**:
  - **Flexible Soft Auth**: Optional Bearer token authentication (`API_SECRET_KEY`) with constant-time verification (`secrets.compare_digest`) and header-based token entry in the UI.
  - **Upload Limits**: 25MB file size cap and strict MIME type / file extension validation (`.pdf`, `.docx`, `.doc`).
  - **CORS Protection**: Environment-controlled allowed origins.
* **OCR-Enhanced Text Extraction**:
  - Automatically parses text from scanned PDFs, embedded images, charts, and flow diagrams in `.pdf` and `.docx` files using `pytesseract` and `Pillow`.
* **Drag-and-Drop File Upload**: Supports PDF (`.pdf`) and Word (`.docx`, `.doc`) documents.
* **Column-Based Analytics Dashboard**: Measures distinct schema columns filled out of **78 total target columns** across all 12 PM template sheets.
* **One-Click Download**: Generates timestamped output files (`processed_YYYYMMDD_HHMMSS_<filename>.xlsx`).

---

## ⚙️ Setup & Installation

### Prerequisites
* Python 3.10+
* Node.js 18+ & npm
* *(Optional for Local AI)* [Ollama](https://ollama.com/) installed and running locally (`ollama pull llama3.1:8b` and `ollama pull nomic-embed-text`)

### 1. Backend Setup
1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables:
   * Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   * Set `GEMINI_API_KEY` for Google Gemini extraction.
   * *(Optional for Azure)* Set `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, and `AZURE_OPENAI_DEPLOYMENT_NAME` for Microsoft Azure OpenAI.
   * *(Optional for Security)* Set `API_SECRET_KEY` to enable Bearer token authentication (leave blank for local dev mode).

5. Start the FastAPI server:
   ```bash
   uvicorn src.api:app --reload --port 8000
   ```

---

### 2. Frontend Setup
1. Navigate to the `frontend/` directory:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
4. Open **http://localhost:5173** in your browser.

---

## 📂 Project Structure

```
pm-onboarding/
├── backend/
│   ├── data/
│   │   ├── input_docs/          # Uploaded input documents
│   │   └── templates/           # Master Excel onboarding template
│   ├── output/
│   │   └── prefilled_templates/ # Generated output Excel files
│   ├── src/
│   │   ├── core/
│   │   │   ├── llm/             # Modular LLM providers (Ollama, Gemini, Azure OpenAI, Factory)
│   │   │   │   ├── azure_provider.py
│   │   │   │   ├── base.py
│   │   │   │   ├── factory.py
│   │   │   │   ├── gemini_provider.py
│   │   │   │   └── ollama_provider.py
│   │   │   ├── rag/             # RAG Module (chunker, vector_store, batch_config, batch_extractor)
│   │   │   ├── document_parser.py
│   │   │   ├── excel_writer.py
│   │   │   ├── metrics.py       # Column-based metrics calculator
│   │   │   └── ocr.py           # Tesseract OCR parser
│   │   ├── api.py               # FastAPI REST & SSE streaming endpoints
│   │   ├── config.py            # Centralized Pydantic settings & security
│   │   ├── mapping.py           # Excel column mapping registry
│   │   └── schema.py            # Pydantic domain models
│   ├── .env.example
│   └── requirements.txt
├── frontend/                    # React + TailwindCSS application
│   ├── src/
│   │   ├── components/          # Header, ProviderSelector, FileUpload, ProgressTracker, ProcessingStats, DownloadCard, Footer
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── .env.example
│   ├── index.html
│   ├── tailwind.config.js
│   ├── vite.config.js
│   └── package.json
├── .gitignore
└── README.md
```
