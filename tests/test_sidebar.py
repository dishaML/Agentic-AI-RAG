import unittest
from streamlit.testing.v1 import AppTest

class SidebarTests(unittest.TestCase):
    def test_sidebar_has_no_overlay_and_all_strategies_work(self):
        app=AppTest.from_file("app.py").run(timeout=120)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.selectbox),0)
        self.assertTrue(app.button[0].disabled)
        for strategy in ["Fixed","Semantic","Hierarchical"]:
            app.radio[0].set_value(strategy).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[1].value,strategy)
