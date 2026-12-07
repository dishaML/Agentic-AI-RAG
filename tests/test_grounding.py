import unittest
from unittest.mock import patch
from src.rag_agent import answer_question

class GroundingTests(unittest.TestCase):
    def test_unusable_evidence_check_never_verifies_answer(self):
        passage = {"source":"demo.pdf","page":1,"text":"The value is 37."}
        for check in ["bad json", "null", "{}", '{"supported":"false"}']:
            with self.subTest(check=check), patch("src.rag_agent.hybrid_search",return_value=[passage]), patch("src.rag_agent.chat",side_effect=["An unverified claim.",check]):
                result=answer_question("What is the value?",[passage],enable_rewriting=False,enable_multihop=False)
                self.assertIn("could not verify",result["answer"])
