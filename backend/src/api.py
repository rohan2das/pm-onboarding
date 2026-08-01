# src/api.py
import os
import sys
import time
import json
import logging
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sse_starlette.sse import EventSourceResponse

# Add src directory to sys.path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from core.document_parser import parse_document
from core.ocr import is_tesseract_available

from core.llm.factory import LLMFactory
from core.llm.ollama_provider import OllamaProvider
from core.excel_writer import append_to_template
from core.metrics import compute_extraction_metrics
from core.rag.chunker import chunk_document
from core.rag.vector_store import DocumentVectorStore
from core.rag.batch_extractor import BatchExtractor
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(
    title="PM Onboarding API",
    description="Backend service for automated Project Management document parsing, RAG-based LLM extraction, and Excel template population.",
    version="2.0.0"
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
    return {"message": "PM Onboarding Automated Pipeline API v2.0 (RAG Batched) is running."}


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
                        "est_time": "~3-8 seconds per batch",
                        "badge_color": "blue"
                    }
                ]
            }
        ]
    }


@app.post("/api/process-stream")
async def process_document_stream(
    file: UploadFile = File(...),
    provider: str = Form("local"),
    model_name: Optional[str] = Form(None)
):
    """
    SSE streaming endpoint: uploads document, runs RAG-based batched extraction pipeline,
    and streams real-time progress events to the frontend.
    """
    filename = file.filename
    if not filename.lower().endswith(('.pdf', '.docx', '.doc')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Only .pdf, .docx, and .doc files are supported."
        )

    # Save uploaded file with timestamp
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

    # Prepare output path
    base_name = os.path.splitext(filename)[0]
    output_filename = f"processed_{timestamp}_{base_name}.xlsx"
    output_file_path = os.path.join(OUTPUT_DIR, output_filename)

    if not os.path.exists(DEFAULT_TEMPLATE_PATH):
        raise HTTPException(status_code=500, detail=f"Master Excel template missing at: {DEFAULT_TEMPLATE_PATH}")

    # Capture closure variables for the generator
    _file_path = file_path
    _provider = provider
    _model_name = model_name
    _output_file_path = output_file_path
    _output_filename = output_filename
    _filename = filename
    _saved_filename = saved_filename
    _timestamp = timestamp

    async def event_generator():
        vector_store = None
        try:
            # --- Stage 1: Document Parsing ---
            ocr_active = is_tesseract_available()
            parse_msg = "Parsing document text & OCR extraction..." if ocr_active else "Parsing document text..."
            yield {
                "event": "stage",
                "data": json.dumps({
                    "stage": "parsing",
                    "status": "processing",
                    "message": parse_msg
                })
            }

            stage1_start = time.time()
            document_text = parse_document(_file_path, enable_ocr=True)
            stage1_duration = round(time.time() - stage1_start, 2)

            if not document_text.strip():
                yield {
                    "event": "error",
                    "data": json.dumps({"message": "Extracted document text is empty."})
                }
                return

            yield {
                "event": "stage",
                "data": json.dumps({
                    "stage": "parsing",
                    "status": "completed",
                    "duration_sec": stage1_duration,
                    "message": f"Parsed {len(document_text)} characters (OCR: {'enabled' if ocr_active else 'disabled/unavailable'})"
                })
            }


            # --- Stage 2: Chunking & Embedding ---
            yield {
                "event": "stage",
                "data": json.dumps({
                    "stage": "embedding",
                    "status": "processing",
                    "message": "Chunking document and building vector index..."
                })
            }

            stage2_start = time.time()
            chunks = chunk_document(document_text, chunk_size=500, overlap=50)
            vector_store = DocumentVectorStore(embedding_model="nomic-embed-text", provider="ollama")
            chunk_count = vector_store.ingest(chunks)
            stage2_duration = round(time.time() - stage2_start, 2)

            yield {
                "event": "stage",
                "data": json.dumps({
                    "stage": "embedding",
                    "status": "completed",
                    "duration_sec": stage2_duration,
                    "message": f"Indexed {chunk_count} document chunks"
                })
            }

            # --- Stage 3: Batched AI Extraction ---
            yield {
                "event": "stage",
                "data": json.dumps({
                    "stage": "extraction",
                    "status": "processing",
                    "message": "Starting batched AI extraction (5 passes)..."
                })
            }

            llm_instance = LLMFactory.get_provider(provider_type=_provider, model_name=_model_name)
            extractor = BatchExtractor(
                vector_store=vector_store,
                provider=llm_instance,
                top_k=8
            )

            merged_data = None
            total_extraction_time = 0

            for progress_event in extractor.extract_all():
                event_type = progress_event.get("event")

                if event_type == "batch":
                    yield {
                        "event": "batch",
                        "data": json.dumps(progress_event)
                    }
                elif event_type == "extraction_complete":
                    merged_data = progress_event.get("merged_data", {})
                    total_extraction_time = progress_event.get("total_extraction_time_sec", 0)

            yield {
                "event": "stage",
                "data": json.dumps({
                    "stage": "extraction",
                    "status": "completed",
                    "duration_sec": total_extraction_time,
                    "message": "All 5 batches completed"
                })
            }

            # --- Stage 4: Excel Writing ---
            yield {
                "event": "stage",
                "data": json.dumps({
                    "stage": "excel",
                    "status": "processing",
                    "message": "Writing data to Excel template..."
                })
            }

            stage4_start = time.time()
            append_to_template(merged_data or {}, DEFAULT_TEMPLATE_PATH, _output_file_path)
            stage4_duration = round(time.time() - stage4_start, 2)

            yield {
                "event": "stage",
                "data": json.dumps({
                    "stage": "excel",
                    "status": "completed",
                    "duration_sec": stage4_duration,
                    "message": "Excel template populated"
                })
            }

            # --- Compute Metrics & Final Event ---
            metrics = compute_extraction_metrics(merged_data or {})
            total_time = round(stage1_duration + stage2_duration + total_extraction_time + stage4_duration, 2)

            yield {
                "event": "complete",
                "data": json.dumps({
                    "status": "success",
                    "filename": _filename,
                    "saved_input_file": _saved_filename,
                    "output_filename": _output_filename,
                    "download_url": f"/api/download/{_output_filename}",
                    "provider_used": _provider,
                    "model_used": _model_name or ("llama3.1:8b" if _provider in ["local", "ollama"] else "gemini-2.5-flash"),
                    "stages": [
                        {"stage_id": "parsing", "name": "Document Parsing", "duration_sec": stage1_duration},
                        {"stage_id": "embedding", "name": "Chunking & Embedding", "duration_sec": stage2_duration},
                        {"stage_id": "extraction", "name": "Batched AI Extraction", "duration_sec": total_extraction_time},
                        {"stage_id": "excel", "name": "Excel Generation", "duration_sec": stage4_duration},
                    ],
                    "total_processing_time_sec": total_time,
                    "metrics": metrics
                })
            }

        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            yield {
                "event": "error",
                "data": json.dumps({"message": str(e)})
            }
        finally:
            if vector_store:
                vector_store.cleanup()

    return EventSourceResponse(event_generator())


# --- Legacy non-streaming endpoint (kept for backward compatibility) ---
@app.post("/api/process")
async def process_document(
    file: UploadFile = File(...),
    provider: str = Form("local"),
    model_name: Optional[str] = Form(None)
):
    """
    Non-streaming fallback endpoint. Uses the old single-pass extraction.
    """
    filename = file.filename
    if not filename.lower().endswith(('.pdf', '.docx', '.doc')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Only .pdf, .docx, and .doc files are supported."
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_filename = f"{timestamp}_{filename}"
    file_path = os.path.join(INPUT_DOCS_DIR, saved_filename)

    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {str(e)}")

    # Stage 1: Document Parsing
    stage1_start = time.time()
    document_text = parse_document(file_path)
    stage1_duration = round(time.time() - stage1_start, 2)

    if not document_text.strip():
        raise HTTPException(status_code=400, detail="Extracted document text is empty.")

    # Stage 2: AI Data Extraction (single-pass legacy)
    stage2_start = time.time()
    llm_instance = LLMFactory.get_provider(provider_type=provider, model_name=model_name)
    extracted_data = llm_instance.extract(document_text)
    stage2_duration = round(time.time() - stage2_start, 2)

    # Stage 3: Excel Writing
    stage3_start = time.time()
    base_name = os.path.splitext(filename)[0]
    output_filename = f"processed_{timestamp}_{base_name}.xlsx"
    output_file_path = os.path.join(OUTPUT_DIR, output_filename)

    if not os.path.exists(DEFAULT_TEMPLATE_PATH):
        raise HTTPException(status_code=500, detail=f"Master Excel template missing at: {DEFAULT_TEMPLATE_PATH}")

    append_to_template(extracted_data, DEFAULT_TEMPLATE_PATH, output_file_path)
    stage3_duration = round(time.time() - stage3_start, 2)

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
