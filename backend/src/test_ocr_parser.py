# src/test_ocr_parser.py
import os
import sys
import fitz
import docx
from PIL import Image, ImageDraw, ImageFont

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from core.ocr import is_tesseract_available, extract_text_from_image
from core.document_parser import parse_document


def create_sample_text_image(filepath: str, text: str):
    """Creates a sample image containing rendered text."""
    img = Image.new('RGB', (600, 200), color=(255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((30, 80), text, fill=(0, 0, 0))
    img.save(filepath)


def create_scanned_pdf(pdf_path: str, image_path: str):
    """Creates a PDF file whose page contains only an image (simulating scanned document)."""
    doc = fitz.open()
    page = doc.new_page(width=600, height=200)
    page.insert_image(fitz.Rect(0, 0, 600, 200), filename=image_path)
    doc.save(pdf_path)
    doc.close()


def test_ocr_pipeline():
    print("=== Testing OCR Module & Document Parser ===")
    tesseract_ok = is_tesseract_available()
    print(f"Tesseract Available: {tesseract_ok}")

    # Create temporary directory for sample test files
    temp_dir = os.path.abspath("temp_test_ocr")
    os.makedirs(temp_dir, exist_ok=True)

    img_path = os.path.join(temp_dir, "sample_chart.png")
    pdf_path = os.path.join(temp_dir, "scanned_sample.pdf")
    target_secret = "CONFIDENTIAL_PROJECT_CHARTER_2026"

    try:
        # Step 1: Create image with text
        create_sample_text_image(img_path, target_secret)
        print(f"Created test image at: {img_path}")

        # Direct OCR test
        img = Image.open(img_path)
        ocr_result = extract_text_from_image(img)
        print(f"Direct Image OCR Result: '{ocr_result}'")

        # Step 2: Create scanned PDF with that image
        create_scanned_pdf(pdf_path, img_path)
        print(f"Created scanned PDF at: {pdf_path}")

        # Step 3: Run parse_document
        extracted_text = parse_document(pdf_path, enable_ocr=True)
        print("\nExtracted Document Text:")
        print("-" * 40)
        print(extracted_text)
        print("-" * 40)

        if tesseract_ok:
            assert target_secret in extracted_text or "CONFIDENTIAL" in extracted_text, "OCR failed to extract target text!"
            print("\n[SUCCESS] OCR Integration Test PASSED!")
        else:

            print("\n[INFO] Tesseract binary not installed on host environment. Fallback test passed without crashing.")


    finally:
        # Cleanup temp files
        for f in [img_path, pdf_path]:
            if os.path.exists(f):
                os.remove(f)
        if os.path.exists(temp_dir):
            os.rmdir(temp_dir)


if __name__ == "__main__":
    test_ocr_pipeline()
