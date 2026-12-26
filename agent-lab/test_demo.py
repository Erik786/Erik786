import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from demo import main
from gate import Gate


def run_demo(*args):
    out = io.StringIO()
    with redirect_stdout(out):
        main(list(args))
    return out.getvalue()


class DemoTests(unittest.TestCase):
    def test_scoped_decisions_without_approval(self):
        with patch.object(Gate, "approve", side_effect=AssertionError("unexpected approval")):
            output = run_demo()
        self.assertIn("EUR 42.00", output)
        rows = [" ".join(line.split()) for line in output.splitlines() if line.startswith("q0")]
        self.assertEqual(rows[:3], [
            "q01 atlas 2026-04-15 CONFLICT AT-MOB-v1 EUR 40.00, AT-TX-v2 EUR 55.00",
            "q02 atlas 2026-02-28 REVIEW AT-TX-v1 EUR 45.00",
            "q03 boreal 2026-04-15 DENY BO-TX-v1 EUR 35.00",
        ])
        self.assertIn("Before approval | BLOCKED", output)
        self.assertIn("Awaiting independent review | 0 mock writes", output)

    def test_explicit_approval_and_replay(self):
        output = run_demo("--simulate-approval")
        self.assertIn("Before approval | BLOCKED", output)
        self.assertIn("Simulated approval by demo-reviewer", output)
        self.assertIn("Changed cap (+1 cent) | BLOCKED", output)
        self.assertIn("Approved evidence | 1 mock write", output)
        self.assertIn("Same event replayed | 0 duplicate writes", output)
        self.assertEqual(output, run_demo("--simulate-approval"))


if __name__ == "__main__":
    unittest.main()
