import PyPDF2
from pptx import Presentation
from pathlib import Path
from typing import Dict, List

def extract_text_from_pdf(file_path: str) -> List[Dict]:
    """Extracts text page by page from a PDF."""
    chunks = []
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as exc:
                raise ValueError("Encrypted PDF could not be opened") from exc
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text and text.strip():
                chunks.append({
                    "text": text.strip(),
                    "source": Path(file_path).name,
                    "page": page_num
                })
    return chunks

def extract_text_from_pptx(file_path: str):
    """Extracts text slide by slide from a PPTX."""
    chunks = []
    prs = Presentation(file_path)
    for slide_num, slide in enumerate(prs.slides, start=1):
        text = ""
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
        if text.strip():
            chunks.append({
                "text": text.strip(),
                "source": Path(file_path).name,
                "page": slide_num
            })
    return chunks

def ingest_document(file_path: str):
    """Routes to the correct extractor based on file extension."""
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext == ".pptx":
        return extract_text_from_pptx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
    