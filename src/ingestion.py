from pptx import Presentation
from pathlib import Path
from typing import Dict, List

def extract_text_from_pdf(file_path: str) -> List[Dict]:
    """Extract digital text, scanned-page OCR and table rows through one pipeline."""
    from src.pdf_evidence import extract_pdf
    rows = extract_pdf(Path(file_path).read_bytes(), ocr=True)
    chunks = []
    for row in rows:
        text = row["text"].strip()
        for table in row["tables"]:
            lines = [" | ".join(str(cell or "").strip() for cell in cells) for cells in table]
            if lines:
                text += "\n\nTable:\n" + "\n".join(lines)
        if text.strip():
            chunks.append({"text": text.strip(), "source": Path(file_path).name, "page": row["page"]})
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
    