# src/core/rag/chunker.py
import re
import logging
from typing import List

logger = logging.getLogger(__name__)


def chunk_document(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Splits document text into overlapping chunks that respect sentence boundaries.

    Args:
        text: Full document text (from document_parser).
        chunk_size: Approximate number of words per chunk.
        overlap: Number of words to overlap between consecutive chunks.

    Returns:
        List of text chunks suitable for embedding and retrieval.
    """
    if not text or not text.strip():
        return []

    # Split into sentences using regex (handles ., !, ? followed by space/newline)
    sentences = re.split(r'(?<=[.!?])\s+|\n{2,}', text.strip())
    # Filter out empty sentences
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return [text.strip()]

    chunks: List[str] = []
    current_chunk_sentences: List[str] = []
    current_word_count = 0

    for sentence in sentences:
        sentence_word_count = len(sentence.split())

        # If adding this sentence exceeds chunk_size and we already have content,
        # finalize the current chunk and start a new one with overlap
        if current_word_count + sentence_word_count > chunk_size and current_chunk_sentences:
            chunk_text = " ".join(current_chunk_sentences)
            chunks.append(chunk_text)

            # Build overlap: take sentences from the end of current chunk
            overlap_sentences: List[str] = []
            overlap_word_count = 0
            for s in reversed(current_chunk_sentences):
                s_words = len(s.split())
                if overlap_word_count + s_words > overlap:
                    break
                overlap_sentences.insert(0, s)
                overlap_word_count += s_words

            current_chunk_sentences = overlap_sentences
            current_word_count = overlap_word_count

        current_chunk_sentences.append(sentence)
        current_word_count += sentence_word_count

    # Don't forget the last chunk
    if current_chunk_sentences:
        chunk_text = " ".join(current_chunk_sentences)
        chunks.append(chunk_text)

    logger.info(f"Document chunked into {len(chunks)} segments (~{chunk_size} words each, {overlap} word overlap)")
    return chunks
