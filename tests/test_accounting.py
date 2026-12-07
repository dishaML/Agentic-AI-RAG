import unittest
from src.accounting import usage_record,estimate_cost
class AccountingTests(unittest.TestCase):
    def test_normalization_and_unknown_cost(self):
        r=usage_record("Anthropic","test",{"usage":{"input_tokens":100,"output_tokens":200}},1.25)
        self.assertIsNone(estimate_cost(r))
        self.assertAlmostEqual(estimate_cost(r,1,2),0.0005)
        self.assertIsNone(estimate_cost(usage_record("x","x",{},0),1,2))
