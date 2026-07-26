# 🚀 AI-Powered Project Management Onboarding Automation

An end-to-end intelligent document processing application that parses Project SOWs, Briefs, and Contracts (`.pdf`, `.docx`), extracts structured data across 12 core Project Management domains using AI (Local Ollama or Google Gemini), and automatically populates a master Excel onboarding template with column-level completion metrics.

---

## 🛠️ Tech Stack

* **Backend**: FastAPI, Python 3.10+, PyMuPDF (`fitz`), python-docx, openpyxl, Ollama SDK, Google GenAI SDK.
* **Frontend**: React 18, Vite, TailwindCSS, Lucide Icons.

---

## 🌟 Key Features

* **Dual Extraction Engines**:
  * **Local LLM (Ollama)**: 100% private processing with dynamic installed model selection (`llama3.1:8b`, etc.) and hardware latency hints.
  * **Cloud API (Google Gemini 2.5 Flash)**: High-speed, high-accuracy cloud extraction.
* **Drag-and-Drop File Upload**: Supports PDF (`.pdf`) and Word (`.docx`, `.doc`) documents.
* **Stage Progress Tracker**: Live progress indicators for *Text Extraction* → *AI Processing* → *Excel Generation*.
* **Column-Based Analytics Dashboard**: Measures distinct schema columns filled out of 78 total target columns across 12 PM template sheets.
* **One-Click Download**: Generates timestamped output files (`processed_YYYYMMDD_HHMMSS_<filename>.xlsx`).

---

## ⚙️ Setup & Installation

### Prerequisites
* Python 3.10+
* Node.js 18+ & npm
* *(Optional for Local AI)* [Ollama](https://ollama.com/) installed and running locally (`ollama pull llama3.1:8b`)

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
   * Set your `GEMINI_API_KEY` in `.env` if using Cloud Extraction.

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
│   │   ├── input_docs/        # Uploaded input documents
│   │   └── templates/         # Master Excel onboarding template
│   ├── output/
│   │   └── prefilled_templates/ # Generated output Excel files
│   ├── src/
│   │   ├── core/
│   │   │   ├── llm/           # Modular LLM providers (Ollama, Gemini, Factory)
│   │   │   ├── document_parser.py
│   │   │   ├── excel_writer.py
│   │   │   └── metrics.py     # Column-based metrics calculator
│   │   ├── api.py             # FastAPI REST endpoints
│   │   ├── mapping.py         # Excel column mapping registry
│   │   └── schema.py          # Pydantic domain models
│   ├── .env.example
│   └── requirements.txt
├── frontend/                  # React + TailwindCSS application
│   ├── src/
│   │   ├── components/        # Header, ProviderSelector, FileUpload, ProgressTracker, etc.
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── tailwind.config.js
│   └── package.json
├── .gitignore
└── README.md
```
