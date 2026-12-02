import unittest
from src.classifier import classify_question, get_routing_strategy
from src.chunking import semantic_chunking, hierarchical_chunking
from src.evaluate import evaluate_answer


class ProjectTests(unittest.TestCase):
    def test_classifier(self):
        self.assertEqual(classify_question("calculate the final percentage"), "numerical")
        self.assertEqual(classify_question("what is a neural network"), "definition")
        self.assertEqual(classify_question("when was the syllabus introduced"), "factual")
        self.assertEqual(classify_question("hi"), "out_of_scope")

    def test_routes(self):
        route = get_routing_strategy("out_of_scope")
        self.assertEqual(route["top_k_retrieval"], 0)
        self.assertFalse(route["use_bm25"])

    def test_chunkers(self):
        pages = [{"text": "First sentence. Second sentence.\n\nThird paragraph.", "source": "a.pdf", "page": 1}]
        semantic = semantic_chunking(pages)
        hierarchical = hierarchical_chunking(pages)
        self.assertTrue(semantic)
        self.assertTrue(hierarchical)
        self.assertEqual(hierarchical[0]["chunk_type"], "hierarchical")
        self.assertIn("parent_text", hierarchical[0])

    def test_evaluation_metrics(self):
        metrics = evaluate_answer(
            "What is neural network?",
            "A neural network learns patterns.",
            ["A neural network learns patterns from data."],
            "A neural network learns patterns.",
        )
        self.assertIn("faithfulness", metrics)


if __name__ == "__main__":
    unittest.main()
