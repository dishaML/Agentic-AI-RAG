"""Smoke-test multipage navigation through the real app entry point."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from streamlit.testing.v1 import AppTest


class NavigationTests(TestCase):
    def test_all_pages_open_without_saved_data(self):
        with patch("src.local_workspace.load", return_value={}), patch("src.local_workspace.save"):
            for path in sorted(Path("pages").glob("*.py")):
                with self.subTest(page=path.name):
                    app = AppTest.from_file("app.py").run(timeout=90)
                    app.switch_page(path.as_posix()).run(timeout=90)
                    self.assertFalse(app.exception)
