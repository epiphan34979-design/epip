import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/grill-my-repo/scripts"))
from drill import check
from report import render


class DrillTests(unittest.TestCase):
    def setUp(self):
        self.source = (ROOT / "examples/checkout/orders.py").read_text()
        self.cases = [dict(stock=stock, sku="tea", units=n)
                      for stock, n in [({"tea": 2}, 2), ({}, 1), ({"tea": 2}, 0), ({"tea": 2}, 1)]]
        self.prompt = check(self.source, 5, dict(cases=self.cases))

    def grade(self, answer):
        return check(self.source, 5, dict(id=self.prompt["id"], cases=self.cases, answer=answer))

    def test_equivalent(self):
        self.assertNotIn("stock.get", self.prompt["snippet"])
        self.assertEqual(self.grade("not (0 < units <= stock.get(sku, 0))")["passed"], 4)

    def test_boundary(self):
        result = self.grade("units <= 0 or stock.get(sku, 0) <= units")
        self.assertEqual(result["passed"], 3)
        self.assertEqual(result["counterexample"]["input"], self.cases[0])

    def test_reject_calls(self):
        with self.assertRaises(ValueError):
            self.grade("print('never run')")

    def test_changed_fixtures(self):
        self.cases.reverse()
        with self.assertRaises(ValueError):
            self.grade("True")

    def test_both_branches_required(self):
        with self.assertRaises(ValueError):
            check(self.source, 5, dict(cases=self.cases[1:3]))

    def test_report(self):
        html = render({"<stock>": [[3, 4, False], [4, 4, True]], "payment": []})
        self.assertIn("&lt;stock&gt;", html)
        self.assertIn("提示后通过", html)
        self.assertIn("未考察", html)
