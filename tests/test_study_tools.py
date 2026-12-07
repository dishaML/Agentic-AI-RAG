import unittest
from datetime import date
from src.study_tools import make_cards,review,evaluate_case
class StudyTests(unittest.TestCase):
    def test_cards_and_schedule(self):
        cards=make_cards([{"source":"a.pdf","page":2,"text":"Photosynthesis converts solar energy into chemical energy."}])
        self.assertTrue(cards)
        self.assertIn("____",cards[0]["question"])
        wrong=review(cards[0],False,date(2026,12,7))
        self.assertEqual(wrong["due"],"2026-12-08")
        self.assertEqual(wrong["misses"],1)
        self.assertEqual(cards[0]["misses"],0)
    def test_metrics(self):
        r=evaluate_case({"answer":"Insufficient evidence","citations":[]},[],should_abstain=True)
        self.assertTrue(r["abstention_correct"])
        self.assertIsNone(r["cost"])
