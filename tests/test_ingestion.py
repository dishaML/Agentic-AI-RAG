import tempfile
from pathlib import Path
from unittest import TestCase
import pymupdf
from src.ingestion import ingest_document
from src.pdf_evidence import evidence_page


class IngestionTests(TestCase):
    def ingest(self, payload):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "course.pdf"
            path.write_bytes(payload)
            return ingest_document(str(path))

    def test_scanned_pdf_uses_normal_ingestion(self):
        with pymupdf.open() as source:
            page = source.new_page()
            page.insert_text((50, 80), "The laboratory has 37 sensors.", fontsize=22)
            png = page.get_pixmap(matrix=pymupdf.Matrix(2, 2)).tobytes("png")
        with pymupdf.open() as scanned:
            scanned.new_page().insert_image(pymupdf.Rect(0, 0, 595, 842), stream=png)
            payload = scanned.tobytes()
            rows = self.ingest(payload)
            image, hits = evidence_page(payload, 1, "The laboratory has 37 sensors.")
            self.assertGreater(hits, 0)
            self.assertTrue(image.startswith(b"\x89PNG"))
        self.assertIn("37 sensors", rows[0]["text"])
        self.assertEqual(rows[0]["source"], "course.pdf")
        self.assertEqual(rows[0]["page"], 1)

    def test_short_digital_text_does_not_require_ocr(self):
        with pymupdf.open() as doc:
            doc.new_page().insert_text((50, 80), "Short note")
            rows = self.ingest(doc.tobytes())
        self.assertEqual(rows[0]["text"], "Short note")

    def test_blank_pdf_returns_no_passages(self):
        with pymupdf.open() as doc:
            doc.new_page()
            self.assertEqual(self.ingest(doc.tobytes()), [])

    def test_corrupt_pdf_rejected(self):
        with self.assertRaises(Exception):
            self.ingest(b"not a PDF")
