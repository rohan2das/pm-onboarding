# src/core/rag/batch_extractor.py
import time
import logging
from typing import Dict, Any, Generator

from .vector_store import DocumentVectorStore
from .batch_config import EXTRACTION_BATCHES
from ..llm.base import BaseLLMProvider

logger = logging.getLogger(__name__)


class BatchExtractor:
    """
    Orchestrates multi-pass RAG extraction across 5 semantic batches.
    For each batch:
      1. Retrieves relevant document chunks from the vector store.
      2. Calls the LLM provider's extract_batch() with focused context + sub-schema.
      3. Yields progress events for SSE streaming.
      4. Merges partial results into a unified MasterExcelTemplate dict.
    """

    def __init__(self, vector_store: DocumentVectorStore, provider: BaseLLMProvider, top_k: int = 8):
        self.vector_store = vector_store
        self.provider = provider
        self.top_k = top_k

    def extract_all(self) -> Generator[Dict[str, Any], None, None]:
        """
        Generator that yields SSE-compatible progress events as it processes each batch,
        and finally yields a 'complete' event with the merged extraction result.
        """
        merged_result: Dict[str, Any] = {}
        batch_durations = []

        for batch in EXTRACTION_BATCHES:
            batch_id = batch["batch_id"]
            batch_name = batch["batch_name"]
            sheet_names = batch["sheet_names"]
            schema_class = batch["schema_class"]
            retrieval_query = batch["retrieval_queries"]

            # Yield: batch started
            yield {
                "event": "batch",
                "batch_id": batch_id,
                "batch_name": batch_name,
                "sheets": sheet_names,
                "status": "processing",
            }

            batch_start = time.time()

            try:
                # Step 1: Retrieve relevant chunks
                retrieved_chunks = self.vector_store.query(
                    query_text=retrieval_query,
                    top_k=self.top_k
                )
                context_text = "\n\n---\n\n".join(retrieved_chunks)

                if not context_text.strip():
                    logger.warning(f"[Batch {batch_id}] No relevant context found for '{batch_name}'. Skipping.")
                    batch_duration = round(time.time() - batch_start, 2)
                    batch_durations.append(batch_duration)
                    yield {
                        "event": "batch",
                        "batch_id": batch_id,
                        "batch_name": batch_name,
                        "sheets": sheet_names,
                        "status": "completed",
                        "duration_sec": batch_duration,
                        "note": "No relevant context found",
                    }
                    continue

                # Step 2: Call LLM with focused context + batch sub-schema
                partial_result = self.provider.extract_batch(
                    context_text=context_text,
                    batch_schema_class=schema_class,
                    batch_config=batch
                )

                # Step 3: Merge partial result into the unified dict
                if isinstance(partial_result, dict):
                    merged_result.update(partial_result)

                batch_duration = round(time.time() - batch_start, 2)
                batch_durations.append(batch_duration)

                logger.info(f"[Batch {batch_id}] '{batch_name}' completed in {batch_duration}s")

                # Yield: batch completed
                yield {
                    "event": "batch",
                    "batch_id": batch_id,
                    "batch_name": batch_name,
                    "sheets": sheet_names,
                    "status": "completed",
                    "duration_sec": batch_duration,
                }

            except Exception as e:
                batch_duration = round(time.time() - batch_start, 2)
                batch_durations.append(batch_duration)
                logger.error(f"[Batch {batch_id}] '{batch_name}' failed: {e}")

                yield {
                    "event": "batch",
                    "batch_id": batch_id,
                    "batch_name": batch_name,
                    "sheets": sheet_names,
                    "status": "error",
                    "duration_sec": batch_duration,
                    "error": str(e),
                }

        # Yield final merged result
        yield {
            "event": "extraction_complete",
            "merged_data": merged_result,
            "total_batches": len(EXTRACTION_BATCHES),
            "total_extraction_time_sec": round(sum(batch_durations), 2),
        }
