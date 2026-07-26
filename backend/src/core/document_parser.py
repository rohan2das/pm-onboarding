# src/core/document_parser.py
import fitz  # PyMuPDF
import docx
import os

def parse_document(file_path: str) -> str:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Missing file: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    if ext == '.pdf':
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text() + "\n"
    elif ext in ['.docx', '.doc']:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            if para.text.strip():
                text += para.text + "\n"
        for table in doc.tables:
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_data:
                    text += " | ".join(row_data) + "\n"
    return text