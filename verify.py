"""Check the unit tests and the public examples with Python 3.10+ offline."""
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(folder, *args, expected=0, stdin=None):
    cmd = [sys.executable, "-B", "-X", "utf8", *args]
    result = subprocess.run(cmd, cwd=ROOT / folder, input=stdin, encoding="utf-8",
                            capture_output=True, timeout=30)
    if result.returncode != expected:
        raise SystemExit(f"{folder} {args} exited {result.returncode}, expected {expected}"
                         f"\n{result.stdout}\n{result.stderr}")
    return result


def require(condition, message):
    if not condition:
        raise SystemExit("FAIL  " + message)
    print("PASS ", message)


def check_suites():
    total = 0
    for folder in ("evals", "outbox", "canary", "retrieval"):
        report = run(folder, "-m", "unittest", "discover").stderr
        count = re.search(r"^Ran (\d+) tests? in ", report, re.MULTILINE)
        if not count or not int(count[1]) or not report.strip().endswith("OK"):
            raise SystemExit(f"Incomplete suite for {folder}\n{report}")
        total += int(count[1])
        print(f"PASS  {folder:<10} {int(count[1]):2} tests")
    return total


def check_examples():
    clean = run("evals", "evaluate.py", "baseline.json").stdout
    faulty = run("evals", "evaluate.py", "candidate.json", expected=1).stdout
    require("6/6 cases passed" in clean and "cases with new failures  3" in faulty,
            "three faulty refund traces detected")
    delivery = run("outbox", "delivery.py").stdout
    require(delivery.splitlines()[-1] == "Tickets in CRM: 1", "one CRM ticket after retry")

    events = run("canary", "canary.py", "--demo").stdout
    report = json.loads(run("canary", "canary.py", "--csv", "-", expected=3, stdin=events).stdout)
    scopes = report["scopes"]
    for label, size, after in (("ALL", 1000, 400), ("EN", 900, 400), ("FR", 100, 1200)):
        old, new = scopes[label]["baseline"], scopes[label]["canary"]
        require(old["n"] == new["n"] == size and old["p95_ms"] == 400
                and new["p95_ms"] == after, f"{label} p95 from 400 to {after} ms")
    require(scopes["ALL"]["decision"] == "PROMOTE"
            and scopes["FR"]["decision"] == report["decision"] == "ROLLBACK",
            "French regression caught despite aggregate pass")

    query = ("retrieve.py", "--workspace", "atlas", "--as-of", "2026-04-01")
    answer = run("retrieval", *query, "What is the equipment return deadline?").stdout
    require("RET-01 v2 §2.2" in answer and "30 jours" in answer, "current policy cited")
    conflict = run("retrieval", *query, "Délai de signalement des dommages au matériel",
                   expected=1).stdout
    require(conflict.startswith("ABSTAIN") and "IT-12" in conflict and "OPS-08" in conflict,
            "conflicting policies cited without choosing a deadline")


if __name__ == "__main__":
    total = check_suites()
    check_examples()
    print(f"\nVerified {total} unit tests and all four examples.")
