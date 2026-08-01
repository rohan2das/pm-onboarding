# src/core/ocr.py
import io
import os
import logging
from typing import Optional
from PIL import Image

logger = logging.getLogger("ocr")

# Flag for pytesseract availability
_PYTESSERACT_AVAILABLE = False
_TESSERACT_INITIALIZED = False

try:
    import pytesseract
    _PYTESSERACT_AVAILABLE = True
except ImportError:
    _PYTESSERACT_AVAILABLE = False


def _init_tesseract_path():
    """
    Attempts to set default Windows PATH for Tesseract if pytesseract is installed but binary is not in PATH.
    """
    global _TESSERACT_INITIALIZED
    if _TESSERACT_INITIALIZED or not _PYTESSERACT_AVAILABLE:
        return

    # Check default Windows installation paths if cmd not found
    common_win_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe")
    ]
    for path in common_win_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            logger.info(f"Set tesseract_cmd to: {path}")
            break

    _TESSERACT_INITIALIZED = True


def is_tesseract_available() -> bool:
    """
    Returns True if pytesseract is installed and the Tesseract OCR binary is executable.
    """
    if not _PYTESSERACT_AVAILABLE:
        return False
    _init_tesseract_path()
    try:
        pytesseract.get_tesseract_version()
        return True
    except Exception as e:
        logger.warning(f"Tesseract OCR executable not accessible: {e}")
        return False


def extract_text_from_image(image: Image.Image) -> str:
    """
    Executes OCR on a PIL Image instance and returns extracted text.
    """
    if not is_tesseract_available():
        return ""

    try:
        # Convert image to RGB mode if RGBA/P for OCR compatibility
        if image.mode not in ("L", "RGB"):
            image = image.convert("RGB")
        text = pytesseract.image_to_string(image)
        return text.strip()
    except Exception as e:
        logger.error(f"OCR execution failed: {e}")
        return ""


def extract_text_from_image_bytes(image_bytes: bytes) -> str:
    """
    Loads raw image bytes into a PIL Image and performs OCR.
    """
    if not image_bytes:
        return ""
    try:
        image = Image.open(io.BytesIO(image_bytes))
        return extract_text_from_image(image)
    except Exception as e:
        logger.error(f"Failed to open image bytes for OCR: {e}")
        return ""
