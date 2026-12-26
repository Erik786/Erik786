import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import canary


def sample():
    out = io.StringIO()
    canary.demo(out)
    return out.getvalue()


def run_cli(data):
    out = io.StringIO()
    with patch("sys.stdin", io.StringIO(data)), redirect_stdout(out):
        code = canary.main(["--csv", "-"])
    return code, json.loads(out.getvalue())


class CanaryTests(unittest.TestCase):
    def test_hidden_regression(self):
        code, report = run_cli(sample())
        self.assertEqual((code, report["decision"]), (3, "ROLLBACK"))
        scopes = report["scopes"]
        self.assertEqual(scopes["ALL"]["decision"], "PROMOTE")
        self.assertEqual(scopes["EN"]["decision"], "PROMOTE")
        self.assertEqual(scopes["FR"]["canary"], {
            "n": 100, "p95_ms": 1200, "failure_pct": 10, "quality_pct": 80})
        self.assertEqual(scopes["ALL"]["canary"]["quality_pct"], 96.2)

    def test_healthy(self):
        healthy = "\n".join(line if not line.startswith("canary-FR-") else
                            line.split(",")[0] + ",canary,FR,400,0,1"
                            for line in sample().splitlines())
        code, report = run_cli(healthy)
        self.assertEqual((code, report["decision"]), (0, "PROMOTE"))

    def test_sparse_or_missing_cohort_prevents_promotion(self):
        for drop in ["canary-FR-0,", "canary-FR-", "baseline-EN-"]:
            data = "\n".join(x for x in sample().splitlines() if not x.startswith(drop))
            code, report = run_cli(data)
            self.assertEqual((code, report["decision"]), (2, "HOLD"))

    def test_invalid_data_fails_closed(self):
        header, first = sample().splitlines()[:2]
        for extra in [first, "x,canary,EN,nan,0,1", "x,canary,EN,inf,0,1",
                      "x,canary,EN,0,0,1", "x,canary,FR,400,1,1",
                      "x,canary,FR,400,0,", "x,random,EN,42,0,1",
                      "x,canary,DE,42,0,1", "too,few", '"unclosed']:
            with self.subTest(extra=extra):
                code, report = run_cli(f"{header}\n{first}\n{extra}\n")
                self.assertEqual((code, report["decision"]), (2, "HOLD"))
                self.assertIn("error", report)
        self.assertIn("error", run_cli("wrong,header")[1])

    def test_nearest_rank_p95(self):
        events = [canary.Event(i, False, True) for i in range(101, 0, -1)]
        self.assertEqual(canary.metrics(events)["p95_ms"], 96)

    def test_fractional_milliseconds_at_the_twenty_percent_boundary(self):
        baseline = dict(p95_ms=100.1, failure_pct=0, quality_pct=100)
        for ms, decision in [(120.11, "PROMOTE"), (120.12, "PROMOTE"), (120.13, "ROLLBACK")]:
            with self.subTest(latency=ms):
                result, _ = canary.judge(baseline, dict(baseline, p95_ms=ms))
                self.assertEqual(result, decision)

    def test_thresholds_and_unhealthy_baseline(self):
        ref = dict(p95_ms=500, failure_pct=1, quality_pct=98)
        edge = dict(p95_ms=600, failure_pct=2, quality_pct=95)
        self.assertEqual(canary.judge(ref, edge)[0], "PROMOTE")
        for key, value in [("p95_ms", 601), ("failure_pct", 2.1), ("quality_pct", 94)]:
            bad = {**edge, key: value}
            self.assertEqual(canary.judge(ref, bad)[0], "ROLLBACK")
        self.assertEqual(canary.judge({**ref, "failure_pct": 5}, ref)[0], "HOLD")


if __name__ == "__main__":
    unittest.main()
