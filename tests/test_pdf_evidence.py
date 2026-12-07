import unittest
import pymupdf
from src.pdf_evidence import evidence_page,extract_pdf
class PDFTests(unittest.TestCase):
    def test_highlight_and_extraction(self):
        with pymupdf.open() as d:
            p=d.new_page();p.insert_text((50,50),"The observatory has 37 sensors.")
            data=d.tobytes()
        image,hits=evidence_page(data,1,"37 sensors")
        self.assertTrue(image.startswith(b"\x89PNG"))
        self.assertGreater(hits,0)
        self.assertIn("37",extract_pdf(data)[0]["text"])
        self.assertEqual(evidence_page(data,1,"nonexistent")[1],0)
        with self.assertRaises(ValueError):evidence_page(data,2,"")
