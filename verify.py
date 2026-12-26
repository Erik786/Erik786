"""Run all examples and check their expected CLI results, entirely offline."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(folder, *args, expected=0, stdin=None):
    cmd = [sys.executable, "-B", *args]
    result = subprocess.run(cmd, cwd=ROOT / folder, input=stdin, text=True,
                            capture_output=True, timeout=30)
    if result.returncode != expected:
        raise SystemExit(f"{folder} {args} exited {result.returncode}, expected {expected}"
                         f"\n{result.stdout}\n{result.stderr}")
    return result.stdout


def require(condition, message):
    if not condition:
        raise SystemExit(message)
    print("PASS", message)


if __name__ == "__main__":
    for directory in ("evals", "outbox", "canary"):
        run(directory, "-m", "unittest", "discover")
        print("PASS", directory, "tests")
    clean = run("evals", "evaluate.py", "baseline.json")
    faulty = run("evals", "evaluate.py", "candidate.json", expected=1)
    require("6/6 cases passed" in clean and "cases with new failures  3" in faulty,
            "three faulty traces detected")
    delivery = run("outbox", "delivery.py")
    require(delivery.splitlines()[-1] == "Tickets in CRM: 1", "one ticket after retry")
    events = run("canary", "canary.py", "--demo")
    report = json.loads(run("canary", "canary.py", "--csv", "-", expected=3, stdin=events))
    require(report["scopes"]["ALL"]["decision"] == "PROMOTE"
            and report["scopes"]["FR"]["decision"] == report["decision"] == "ROLLBACK",
            "French regression caught despite aggregate pass")
