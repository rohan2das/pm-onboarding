# src/api.py
import os
import sys
import time
import logging
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

# Add src directory to sys.path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from core.document_parser import parse_document
from core.llm.factory import LLMFactory
from core.llm.ollama_provider import OllamaProvider
from core.excel_writer import append_to_template
from core.metrics import compute_extraction_metrics
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(
    title="PM Onboarding API",
    description="Backend service for automated Project Management document parsing, LLM extraction, and Excel template population.",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INPUT_DOCS_DIR = os.path.join(BASE_DIR, "data", "input_docs")
TEMPLATES_DIR = os.path.join(BASE_DIR, "data", "templates")
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "prefilled_templates")

# Ensure required directories exist
os.makedirs(INPUT_DOCS_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

DEFAULT_TEMPLATE_PATH = os.path.join(TEMPLATES_DIR, "onbpardingTemplate.xlsx")


@app.get("/")
def read_root():
    return {"message": "PM Onboarding Automated Pipeline API is running."}


@app.get("/api/providers")
def get_providers():
    """
    Returns available LLM providers and dynamic list of installed Ollama models with speed/compute hints.
    """
    ollama_models = OllamaProvider.list_models()
    gemini_key_present = bool(os.environ.get("GEMINI_API_KEY"))
    
    return {
        "providers": [
            {
                "id": "local",
                "name": "Local LLM (Ollama)",
                "description": "Runs locally on host hardware. Private and no API cost.",
                "available": True,
                "models": ollama_models
            },
            {
                "id": "cloud",
                "name": "Cloud API (Google Gemini Flash)",
                "description": "High performance cloud model (gemini-2.5-flash). Fast and highly accurate.",
                "available": gemini_key_present,
                "models": [
                    {
                        "id": "gemini-2.5-flash",
                        "name": "Gemini 2.5 Flash",
                        "speed": "Ultra Fast",
                        "est_time": "~3-8 seconds",
                        "badge_color": "blue"
                    }
                ]
            }
        ]
    }


@app.post("/api/process")
async def process_document(
    file: UploadFile = File(...),
    provider: str = Form("local"),
    model_name: Optional[str] = Form(None)
):
    """
    Uploads document, runs 3-stage extraction pipeline, and generates populated Excel file.
    """
    filename = file.filename
    if not filename.lower().endswith(('.pdf', '.docx', '.doc')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Only .pdf, .docx, and .doc files are supported."
        )

    # 1. Save uploaded file with timestamp (YYYYMMDD_HHMMSS_filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_filename = f"{timestamp}_{filename}"
    file_path = os.path.join(INPUT_DOCS_DIR, saved_filename)
    
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        logger.error(f"File save error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {str(e)}")

    # Stage 1: Document Parsing
    stage1_start = time.time()
    try:
        document_text = parse_document(file_path)
    except Exception as e:
        logger.error(f"Document parsing error: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to parse document: {str(e)}")
    stage1_duration = round(time.time() - stage1_start, 2)

    if not document_text.strip():
        raise HTTPException(status_code=400, detail="Extracted document text is empty.")

    # Stage 2: AI Data Extraction
    stage2_start = time.time()
    try:
        llm_instance = LLMFactory.get_provider(provider_type=provider, model_name=model_name)
        extracted_data = llm_instance.extract(document_text)
    except Exception as e:
        logger.error(f"LLM extraction error: {e}")
        raise HTTPException(status_code=500, detail=f"AI Data Extraction failed: {str(e)}")
    stage2_duration = round(time.time() - stage2_start, 2)

    # Stage 3: Excel Writing
    stage3_start = time.time()
    base_name = os.path.splitext(filename)[0]
    output_filename = f"processed_{timestamp}_{base_name}.xlsx"
    output_file_path = os.path.join(OUTPUT_DIR, output_filename)

    if not os.path.exists(DEFAULT_TEMPLATE_PATH):
        raise HTTPException(status_code=500, detail=f"Master Excel template missing at: {DEFAULT_TEMPLATE_PATH}")

    try:
        append_to_template(extracted_data, DEFAULT_TEMPLATE_PATH, output_file_path)
    except Exception as e:
        logger.error(f"Excel writing error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate Excel file: {str(e)}")
    stage3_duration = round(time.time() - stage3_start, 2)

    # Compute Extraction Metrics & Summary
    metrics = compute_extraction_metrics(extracted_data)

    return {
        "status": "success",
        "filename": filename,
        "saved_input_file": saved_filename,
        "output_filename": output_filename,
        "download_url": f"/api/download/{output_filename}",
        "provider_used": provider,
        "model_used": model_name or ("llama3.1:8b" if provider in ["local", "ollama"] else "gemini-2.5-flash"),
        "stages": [
            {"stage_id": "parsing", "name": "Text Extraction", "status": "completed", "duration_sec": stage1_duration},
            {"stage_id": "extraction", "name": "AI Processing", "status": "completed", "duration_sec": stage2_duration},
            {"stage_id": "excel", "name": "Excel Generation", "status": "completed", "duration_sec": stage3_duration}
        ],
        "total_processing_time_sec": round(stage1_duration + stage2_duration + stage3_duration, 2),
        "metrics": metrics
    }


@app.get("/api/download/{filename}")
def download_file(filename: str):
    """
    Serves generated Excel files for download.
    """
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Requested output file not found.")

    return FileResponse(
        path=file_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename
    )
