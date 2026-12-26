"""Read-only deployment gate for AI inference. Python 3.10+."""
import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

FIELDS = ("request_id", "variant", "cohort", "latency_ms", "failed", "quality_pass")
VARIANTS = ("baseline", "canary")
MIN_N = 100
# Metric, absolute limit, permitted change, direction. Rates use percentage points.
LIMITS = (
    ("p95_ms", 800, 1.20, "max_ratio"),
    ("failure_pct", 2, 1, "max"),
    ("quality_pct", 95, 3, "min"),
)
EXIT = {"PROMOTE": 0, "HOLD": 2, "ROLLBACK": 3}


@dataclass(frozen=True)
class Event:
    latency: float
    failed: bool
    quality: bool


def read_events(stream, cohorts):
    reader = csv.reader(stream, strict=True)
    if tuple(next(reader, [])) != FIELDS:
        raise ValueError("CSV header must be " + ",".join(FIELDS))
    seen = set()
    groups = defaultdict(list)
    for row in reader:
        if len(row) != len(FIELDS):
            raise ValueError(f"line {reader.line_num}: wrong column count")
        key, variant, cohort, raw, failed, quality = (value.strip() for value in row)
        error = f"line {reader.line_num}: "
        if not key or key in seen:
            raise ValueError(error + "empty or duplicate request_id")
        if variant not in VARIANTS or cohort not in cohorts:
            raise ValueError(error + "unknown variant or cohort")
        if failed not in ("0", "1") or quality not in ("0", "1") or failed == quality == "1":
            raise ValueError(error + "invalid or contradictory outcome flags")
        try:
            latency = float(raw)
        except ValueError:
            raise ValueError(error + "invalid latency") from None
        if not math.isfinite(latency) or latency <= 0:
            raise ValueError(error + "latency must be finite and positive")
        seen.add(key)
        event = Event(latency, failed == "1", quality == "1")
        groups[cohort, variant].append(event)
        groups["ALL", variant].append(event)
    return groups


def metrics(events):
    n = len(events)
    if not n:
        return {"n": 0}
    p95 = sorted(e.latency for e in events)[(95 * n - 1) // 100]
    return {"n": n, "p95_ms": p95,
            "failure_pct": 100 * sum(e.failed for e in events) / n,
            "quality_pct": 100 * sum(e.quality for e in events) / n}


def judge(baseline, canary):
    reasons, baseline_issues = [], []
    for metric, limit, tolerance, direction in LIMITS:
        ref, cur = baseline[metric], canary[metric]
        lower = direction == "min"
        if (lower and ref < limit) or (not lower and ref > limit):
            baseline_issues.append(f"baseline {metric} outside SLO")
        if (lower and cur < limit) or (not lower and cur > limit):
            reasons.append(f"canary {metric} outside SLO")
        adverse = ref - cur if lower else cur - ref
        if direction == "max_ratio":
            # Compare decimal milliseconds at the inclusive boundary. A binary
            # float product can put 100.1 * 1.2 just below the permitted 120.12.
            regression = Decimal(str(cur)) > Decimal(str(ref)) * Decimal(str(tolerance))
        else:
            regression = adverse > tolerance + 1e-9
        if regression:
            reasons.append(f"canary {metric} regressed")
    # If production itself is unhealthy, the rollback target needs human review.
    if baseline_issues:
        return "HOLD", baseline_issues + reasons
    return ("ROLLBACK" if reasons else "PROMOTE"), reasons


def evaluate(stream, cohorts=("EN", "FR")):
    if (len(cohorts) != len(set(cohorts)) or not cohorts
            or any(not c.strip() or c == "ALL" for c in cohorts)):
        raise ValueError("cohorts must be unique, nonempty and exclude ALL")
    groups = read_events(stream, cohorts)
    scopes = {}
    decision = "PROMOTE"
    for cohort in ("ALL", *cohorts):
        b, c = (metrics(groups[cohort, arm]) for arm in VARIANTS)
        if min(b["n"], c["n"]) < MIN_N:
            status, reasons = "HOLD", [f"need {MIN_N} requests per variant"]
        else:
            status, reasons = judge(b, c)
        scopes[cohort] = {"decision": status, "reasons": reasons, "baseline": b, "canary": c}
        if status == "HOLD" or (decision != "HOLD" and status == "ROLLBACK"):
            decision = status
    return {"decision": decision, "scopes": scopes}


def demo(stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(FIELDS)
    for variant in VARIANTS:
        for cohort, n in (("EN", 900), ("FR", 100)):
            bad = variant == "canary" and cohort == "FR"
            for i in range(n):
                late = bad and i % 100 < 10
                failed = i % 100 < (10 if bad else 1)
                quality = i % 100 >= (20 if bad else 2)
                writer.writerow((f"{variant}-{cohort}-{i}", variant, cohort,
                                 1200 if late else 400, int(failed), int(quality)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true", help="emit deterministic CSV and exit")
    source.add_argument("--csv", metavar="PATH", help="use - for standard input")
    parser.add_argument("--cohorts", default="EN,FR", help="expected cohorts, comma-separated")
    args = parser.parse_args(argv)
    if args.demo:
        demo(sys.stdout)
        return 0
    cohorts = tuple(c.strip() for c in args.cohorts.split(","))
    try:
        if args.csv == "-":
            result = evaluate(sys.stdin, cohorts)
        else:
            with open(args.csv, encoding="utf-8-sig", newline="") as stream:
                result = evaluate(stream, cohorts)
    except (ValueError, csv.Error, OSError) as exc:
        result = {"decision": "HOLD", "error": str(exc)}
    print(json.dumps(result, indent=2, allow_nan=False))
    return EXIT[result["decision"]]


if __name__ == "__main__":
    sys.exit(main())
