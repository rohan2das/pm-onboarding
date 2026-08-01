# src/core/document_parser.py
import fitz  # PyMuPDF
import docx
import os
import logging
from PIL import Image
from core.ocr import extract_text_from_image, extract_text_from_image_bytes, is_tesseract_available

logger = logging.getLogger("document_parser")


def parse_document(file_path: str, enable_ocr: bool = True, min_text_threshold: int = 1000) -> str:
    """
    Parses PDF and Word (.docx/.doc) documents into text.
    If enable_ocr is True and Tesseract is available:
    - Automatically performs OCR on scanned PDF pages (where extracted text < min_text_threshold).
    - Extracts embedded images/charts/diagrams in PDF pages and performs OCR on them.
    - Extracts embedded image shapes in DOCX documents and performs OCR on them.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Missing file: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    text_blocks = []
    ocr_active = enable_ocr and is_tesseract_available()

    if enable_ocr and not ocr_active:
        logger.info("OCR requested, but Tesseract binary is not installed or available on host. Proceeding with standard text extraction.")

    if ext == '.pdf':
        with fitz.open(file_path) as doc:
            for page_num, page in enumerate(doc, start=1):
                page_text = page.get_text()

                # Scenario 1: Scanned or Low-Text PDF Page -> Full Page OCR
                if ocr_active and len(page_text.strip()) < min_text_threshold:
                    try:
                        # Render page to high-res pixmap (dpi=200)
                        pix = page.get_pixmap(dpi=200)
                        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        ocr_text = extract_text_from_image(img)
                        if ocr_text:
                            page_text = f"[OCR Extracted Page {page_num}]\n{ocr_text}\n"
                    except Exception as e:
                        logger.error(f"Failed page-level OCR on PDF page {page_num}: {e}")

                if page_text.strip():
                    text_blocks.append(page_text.strip())

                # Scenario 2: Embedded Images / Diagrams in PDF Page
                if ocr_active:
                    try:
                        image_list = page.get_images(full=True)
                        for img_index, img_info in enumerate(image_list, start=1):
                            xref = img_info[0]
                            base_image = doc.extract_image(xref)
                            image_bytes = base_image.get("image")
                            width = base_image.get("width", 0)
                            height = base_image.get("height", 0)

                            # Filter out small UI icons/decorations (< 100x100 pixels)
                            if width >= 100 and height >= 100 and image_bytes:
                                img_ocr_text = extract_text_from_image_bytes(image_bytes)
                                if img_ocr_text:
                                    text_blocks.append(
                                        f"[OCR Content from Diagram/Image on Page {page_num} #{img_index}]:\n{img_ocr_text}"
                                    )
                    except Exception as e:
                        logger.error(f"Failed embedded image OCR on PDF page {page_num}: {e}")

    elif ext in ['.docx', '.doc']:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            if para.text.strip():
                text_blocks.append(para.text.strip())
        for table in doc.tables:
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_data:
                    text_blocks.append(" | ".join(row_data))

        # Scenario 3: Embedded Images in DOCX Document
        if ocr_active:
            try:
                img_count = 0
                for rel_id, rel in doc.part.rels.items():
                    if "image" in rel.target_ref:
                        img_count += 1
                        image_bytes = rel.target_part.blob
                        img_ocr_text = extract_text_from_image_bytes(image_bytes)
                        if img_ocr_text:
                            text_blocks.append(
                                f"[OCR Content from Embedded Image #{img_count}]:\n{img_ocr_text}"
                            )
            except Exception as e:
                logger.error(f"Failed embedded image OCR on DOCX document: {e}")

    return "\n\n".join(block for block in text_blocks if block)