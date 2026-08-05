# src/api.py
import os
import sys
import time
import json
import secrets
import logging
import asyncio
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request, Depends, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sse_starlette.sse import EventSourceResponse

# Add src directory to sys.path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from config import settings
from core.document_parser import parse_document
from core.ocr import is_tesseract_available

from core.llm.factory import LLMFactory
from core.llm.ollama_provider import OllamaProvider
from core.excel_writer import append_to_template
from core.metrics import compute_extraction_metrics
from core.rag.chunker import chunk_document
from core.rag.vector_store import DocumentVectorStore
from core.rag.batch_extractor import BatchExtractor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(
    title=settings.APP_NAME,
    description="Backend service for automated Project Management document parsing, RAG-based LLM extraction, and Excel template population.",
    version="2.2.0"
)

# Enable CORS with origins configured via settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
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

# --- Security: Bearer Token Scheme ---
security = HTTPBearer(auto_error=False)


async def verify_bearer_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    token_query: Optional[str] = Query(None, alias="token")
):
    """
    Flexible Soft Auth Mode verification logic:
    1. If API_SECRET_KEY is empty/omitted in .env -> Auth is disabled (Local Dev/Staging Mode).
    2. If API_SECRET_KEY is defined in .env -> Header or query param (for SSE) must match API_SECRET_KEY.
    """
    if not settings.is_auth_enabled:
        return True

    provided_token = None
    if credentials and credentials.credentials:
        provided_token = credentials.credentials
    elif token_query:
        provided_token = token_query

    if not provided_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please provide a valid Bearer token in header or 'token' query param.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not secrets.compare_digest(provided_token, settings.API_SECRET_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Secret Key.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return True


# --- Security: Upload Guardrails ---
async def validate_uploaded_file(file: UploadFile):
    """
    Enforces upload guardrails: File size cap (25MB default) and extension validation.
    """
    filename = file.filename or ""
    file_ext = os.path.splitext(filename)[1].lower()

    if file_ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{file_ext}'. Allowed formats: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )

    content = await file.read()
    if len(content) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB}MB."
        )

    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty (0 bytes)."
        )

    await file.seek(0)
    return content


@app.get("/")
def read_root():
    return {
        "message": "PM Onboarding Automated Pipeline API v2.2 (Heartbeat SSE Stream & Resilient Task Recovery) is running.",
        "auth_mode": "Enabled (Strict)" if settings.is_auth_enabled else "Disabled (Soft/Dev)",
        "azure_configured": settings.is_azure_configured
    }


@app.get("/api/providers")
def get_providers(authenticated: bool = Depends(verify_bearer_token)):
    """
    Returns available LLM providers dynamically.
    """
    ollama_models = OllamaProvider.list_models()
    gemini_key_present = bool(settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY"))
    azure_configured = settings.is_azure_configured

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
            },
            {
                "id": "azure",
                "name": "Enterprise AI (Microsoft Azure OpenAI)",
                "description": "Microsoft Azure OpenAI deployment (gpt-4o / gpt-4o-mini) for enterprise compliance.",
                "available": azure_configured,
                "models": [
                    {
                        "id": settings.AZURE_OPENAI_DEPLOYMENT_NAME or "gpt-4o",
                        "name": f"Azure Deployment ({settings.AZURE_OPENAI_DEPLOYMENT_NAME or 'gpt-4o'})",
                        "speed": "High Speed",
                        "est_time": "~3-6 seconds per batch",
                        "badge_color": "purple"
                    }
                ]
            }
        ]
    }


@app.get("/api/check-output/{output_filename}")
def check_output_file(output_filename: str, authenticated: bool = Depends(verify_bearer_token)):
    """
    Task recovery endpoint: Checks if a generated Excel output file exists in OUTPUT_DIR.
    Used by frontend if SSE stream drops during long processing tasks.
    """
    safe_filename = os.path.basename(output_filename)
    file_path = os.path.join(OUTPUT_DIR, safe_filename)

    if os.path.exists(file_path):
        return {
            "status": "ready",
            "output_filename": safe_filename,
            "download_url": f"/api/download/{safe_filename}",
            "file_size_bytes": os.path.getsize(file_path)
        }

    return {"status": "processing", "output_filename": safe_filename}


@app.post("/api/process-stream")
async def process_document_stream(
    file: UploadFile = File(...),
    provider: str = Form("local"),
    model_name: Optional[str] = Form(None),
    authenticated: bool = Depends(verify_bearer_token)
):
    """
    Resilient SSE streaming endpoint with 5s Heartbeat Pings:
    Runs parsing, chunking, RAG extraction, and Excel creation in a background executor thread
    while sending continuous 5-second heartbeats down the SSE stream to prevent TCP socket / proxy timeouts.
    """
    content = await validate_uploaded_file(file)
    filename = os.path.basename(file.filename or "uploaded_doc.pdf")

    # Save uploaded file with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_filename = f"{timestamp}_{filename}"
    file_path = os.path.join(INPUT_DOCS_DIR, saved_filename)

    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        logger.error(f"File save error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {str(e)}")

    base_name = os.path.splitext(filename)[0]
    output_filename = f"processed_{timestamp}_{base_name}.xlsx"
    output_file_path = os.path.join(OUTPUT_DIR, output_filename)

    if not os.path.exists(DEFAULT_TEMPLATE_PATH):
        raise HTTPException(status_code=500, detail=f"Master Excel template missing at: {DEFAULT_TEMPLATE_PATH}")

    # Create thread-safe asyncio Queue and Event Loop reference
    event_queue: asyncio.Queue = asyncio.Queue()
    main_loop = asyncio.get_running_loop()

    def send_event_sync(event_dict: dict):
        """Thread-safe helper to push SSE events to the asyncio Queue."""
        asyncio.run_coroutine_threadsafe(event_queue.put(event_dict), main_loop)

    def run_pipeline_sync():
        """Executes full processing pipeline synchronously in a background thread."""
        vector_store = None
        try:
            # Stage 1: Parsing
            ocr_active = is_tesseract_available()
            parse_msg = "Parsing document text & OCR extraction..." if ocr_active else "Parsing document text..."
            send_event_sync({
                "event": "stage",
                "data": json.dumps({"stage": "parsing", "status": "processing", "message": parse_msg})
            })

            stage1_start = time.time()
            document_text = parse_document(file_path, enable_ocr=True)
            stage1_duration = round(time.time() - stage1_start, 2)

            if not document_text.strip():
                send_event_sync({"event": "error", "data": json.dumps({"message": "Extracted document text is empty."})})
                return

            send_event_sync({
                "event": "stage",
                "data": json.dumps({
                    "stage": "parsing",
                    "status": "completed",
                    "duration_sec": stage1_duration,
                    "message": f"Parsed {len(document_text)} characters (OCR: {'enabled' if ocr_active else 'disabled'})"
                })
            })

            # Stage 2: Chunking & Embedding
            send_event_sync({
                "event": "stage",
                "data": json.dumps({"stage": "embedding", "status": "processing", "message": "Chunking document and building vector index..."})
            })

            stage2_start = time.time()
            chunks = chunk_document(document_text, chunk_size=500, overlap=50)
            vector_store = DocumentVectorStore(embedding_model="nomic-embed-text", provider="ollama")
            chunk_count = vector_store.ingest(chunks)
            stage2_duration = round(time.time() - stage2_start, 2)

            send_event_sync({
                "event": "stage",
                "data": json.dumps({
                    "stage": "embedding",
                    "status": "completed",
                    "duration_sec": stage2_duration,
                    "message": f"Indexed {chunk_count} document chunks"
                })
            })

            # Stage 3: Batched AI Extraction
            send_event_sync({
                "event": "stage",
                "data": json.dumps({"stage": "extraction", "status": "processing", "message": f"Starting batched AI extraction via '{provider}' (5 passes)..."})
            })

            llm_instance = LLMFactory.get_provider(provider_type=provider, model_name=model_name)
            extractor = BatchExtractor(vector_store=vector_store, provider=llm_instance, top_k=8)

            merged_data = None
            total_extraction_time = 0

            for progress_event in extractor.extract_all():
                event_type = progress_event.get("event")
                if event_type == "batch":
                    send_event_sync({"event": "batch", "data": json.dumps(progress_event)})
                elif event_type == "extraction_complete":
                    merged_data = progress_event.get("merged_data", {})
                    total_extraction_time = progress_event.get("total_extraction_time_sec", 0)

            send_event_sync({
                "event": "stage",
                "data": json.dumps({"stage": "extraction", "status": "completed", "duration_sec": total_extraction_time, "message": "All 5 batches completed"})
            })

            # Stage 4: Excel Generation
            send_event_sync({
                "event": "stage",
                "data": json.dumps({"stage": "excel", "status": "processing", "message": "Writing data to Excel template..."})
            })

            stage4_start = time.time()
            append_to_template(merged_data or {}, DEFAULT_TEMPLATE_PATH, output_file_path)
            stage4_duration = round(time.time() - stage4_start, 2)

            send_event_sync({
                "event": "stage",
                "data": json.dumps({"stage": "excel", "status": "completed", "duration_sec": stage4_duration, "message": "Excel template populated"})
            })

            # Final Completion Event
            metrics = compute_extraction_metrics(merged_data or {})
            total_time = round(stage1_duration + stage2_duration + total_extraction_time + stage4_duration, 2)

            send_event_sync({
                "event": "complete",
                "data": json.dumps({
                    "status": "success",
                    "filename": filename,
                    "saved_input_file": saved_filename,
                    "output_filename": output_filename,
                    "download_url": f"/api/download/{output_filename}",
                    "provider_used": provider,
                    "model_used": model_name or ("llama3.1:8b" if provider in ["local", "ollama"] else "gemini-2.5-flash"),
                    "stages": [
                        {"stage_id": "parsing", "name": "Document Parsing", "duration_sec": stage1_duration},
                        {"stage_id": "embedding", "name": "Chunking & Embedding", "duration_sec": stage2_duration},
                        {"stage_id": "extraction", "name": "Batched AI Extraction", "duration_sec": total_extraction_time},
                        {"stage_id": "excel", "name": "Excel Generation", "duration_sec": stage4_duration},
                    ],
                    "total_processing_time_sec": total_time,
                    "metrics": metrics
                })
            })

        except Exception as e:
            logger.error(f"Pipeline execution error: {e}")
            send_event_sync({"event": "error", "data": json.dumps({"message": str(e)})})
        finally:
            if vector_store:
                vector_store.cleanup()
            # Send Sentinel to close Queue loop
            send_event_sync({"event": "close"})

    # Launch background thread execution
    main_loop.run_in_executor(None, run_pipeline_sync)

    async def sse_event_stream():
        """
        Async generator for SSE streaming with 5-second heartbeats.
        Guarantees continuous data flow down the TCP socket so proxies and browsers never timeout!
        """
        while True:
            try:
                # Wait up to 5 seconds for next event from worker thread
                item = await asyncio.wait_for(event_queue.get(), timeout=5.0)

                if item.get("event") == "close":
                    break

                yield item

            except asyncio.TimeoutError:
                # Send SSE ping heartbeat every 5s during long LLM extraction passes
                yield {
                    "event": "ping",
                    "data": json.dumps({"status": "heartbeat", "time": time.time()})
                }

    return EventSourceResponse(sse_event_stream(), ping=10)


@app.get("/api/download/{filename}")
def download_file(filename: str, authenticated: bool = Depends(verify_bearer_token)):
    """
    Serves generated Excel files for download. Sanitize filename against directory traversal.
    """
    safe_filename = os.path.basename(filename)
    file_path = os.path.join(OUTPUT_DIR, safe_filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Requested output file not found.")

    return FileResponse(
        path=file_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=safe_filename
    )
