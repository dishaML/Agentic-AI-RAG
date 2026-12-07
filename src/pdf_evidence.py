"""PDF evidence rendering. No remote document transmission."""
import re
import os
from pathlib import Path
import pymupdf

def ocr_textpage(page):
    return page.get_textpage_ocr(language="eng", dpi=150, tessdata=os.getenv("TESSDATA_PREFIX") or str(Path(__file__).resolve().parent.parent / ".venv/live/tessdata"))


def evidence_page(payload,page_number,passage):
    with pymupdf.open(stream=payload,filetype="pdf") as doc:
        if not 1<=page_number<=len(doc):raise ValueError("Page outside document")
        page=doc[page_number-1]
        textpage = ocr_textpage(page) if not page.get_text().strip() and page.get_images() else page.get_textpage()
        matches=page.search_for(passage.strip(), textpage=textpage) if passage.strip() else []
        if not matches:
            for sentence in re.split(r"(?<=[.!?])\s+",passage):
                if len(sentence.strip())>20:matches.extend(page.search_for(sentence.strip(), textpage=textpage))
        # OCR spaces can have zero-height boxes; they are not drawable annotations.
        matches = [rect for rect in matches if not rect.is_empty and not rect.is_infinite]
        for rect in matches:page.add_highlight_annot(rect)
        return page.get_pixmap(matrix=pymupdf.Matrix(1.4,1.4)).tobytes("png"),len(matches)

def extract_pdf(payload,ocr=False):
    rows=[]
    with pymupdf.open(stream=payload,filetype="pdf") as doc:
        if doc.needs_pass and not doc.authenticate(""):raise ValueError("Password-protected PDFs are not supported")
        if len(doc)>200:raise ValueError("Maximum 200 pages")
        for i,page in enumerate(doc):
            text=page.get_text()
            if ocr and not text.strip() and page.get_images():
                tp=ocr_textpage(page)
                text=page.get_text(textpage=tp)
            tables=[t.extract() for t in page.find_tables().tables]
            rows.append({"page":i+1,"text":text,"tables":tables})
    return rows
