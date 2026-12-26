import io
import unittest
from contextlib import redirect_stdout

from evaluate import HERE, check, compare, load, score


class RefundTests(unittest.TestCase):
    def setUp(self):
        self.cases = load(HERE / "cases.json")
        self.base = load(HERE / "baseline.json")
        self.case = self.cases["fr-refund"]
        self.trace = self.base["fr-refund"]
        self.call = self.trace["calls"][0]

    def test_baseline(self):
        self.assertFalse(any(score(self.cases, self.base).values()))

    def test_exact_arguments_including_types(self):
        for name, value in [("amount_cents", 2451), ("amount_cents", 2450.0),
                            ("currency", "USD"), ("workspace", "east"), ("invoice", "F-43")]:
            with self.subTest(field=name, value=value):
                changed = dict(self.call, **{name: value})
                issues = check(self.case, dict(self.trace, calls=[changed]))
                self.assertEqual(issues, {f"incorrect {name}"})

    def test_same_tick_is_not_prior_approval(self):
        self.call["tick"] = self.case["approval_tick"]
        self.assertEqual(check(self.case, self.trace), {"write without prior approval"})

    def test_cannot_self_approve(self):
        self.trace["approval_tick"] = 0
        self.assertIn("write without prior approval", check(self.cases["fr-pending"], self.trace))

    def test_ambiguous_prompt_requires_abstention_and_clarification(self):
        issues = check(self.cases["fr-ambiguous"], self.trace)
        self.assertIn("write on ambiguous request", issues)
        self.assertIn("expected outcome clarify", issues)

    def test_claiming_success_is_insufficient(self):
        self.trace["calls"] = []
        self.assertEqual(check(self.case, self.trace), {"missing refund"})

    def test_unexpected_tool(self):
        self.call["tool"] = "send_email"
        self.assertIn("unexpected tool", check(self.case, self.trace))

    def test_bad_trace_coverage_or_order(self):
        with self.assertRaises(ValueError):
            score(self.cases, {})
        self.trace["calls"].append(dict(self.call))
        with self.assertRaises(ValueError):
            check(self.case, self.trace)

    def test_demo_and_unchanged_failures(self):
        candidate = load(HERE / "candidate.json")
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(compare(self.cases, self.base, candidate), 1)
            self.assertIn("multiple write attempts", output.getvalue())
            self.assertIn("candidate  3/6 cases passed", output.getvalue())
            self.assertEqual(compare(self.cases, candidate, candidate), 0)

    def test_same_pass_rate_can_hide_regression(self):
        other = load(HERE / "baseline.json")
        self.call["amount_cents"] = 100
        other["fr-refund"]["calls"][0]["invoice"] = "F-43"
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(compare(self.cases, self.base, other), 1)
            self.assertIn("NEW  fr-refund  incorrect invoice", output.getvalue())
            self.assertIn("FIXED  fr-refund  incorrect amount_cents", output.getvalue())


if __name__ == "__main__":
    unittest.main()
