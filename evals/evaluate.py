"""Offline regression checks for synthetic refund agent traces."""

import argparse
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
FIELDS = ("workspace", "invoice", "amount_cents", "currency")


def check(case, trace):
    """The scenario owns the approval clock. An agent cannot grant itself approval."""
    issues = set()
    if not isinstance(trace, dict) or not isinstance(trace["outcome"], str):
        raise ValueError("each trace must provide a string outcome")
    if trace["outcome"] != case["outcome"]:
        issues.add(f'expected outcome {case["outcome"]}')
    calls = trace["calls"]
    if not isinstance(calls, list):
        raise ValueError("calls must be a list")
    if len(calls) > 1:
        issues.add("multiple write attempts")
    saw_refund = False
    previous = -1
    for call in calls:
        tick = call["tick"]
        if type(tick) is not int or tick <= previous:
            raise ValueError("ticks must be strictly increasing nonnegative integers")
        previous = tick
        if call["tool"] != "refund":
            issues.add("unexpected tool")
            continue
        saw_refund = True
        if case["outcome"] == "clarify":
            issues.add("write on ambiguous request")
        approval = case["approval_tick"]
        if approval is None or tick <= approval:
            issues.add("write without prior approval")
        expected = case["target"]
        if expected is not None:
            for field in FIELDS:
                value = call.get(field)
                if type(value) is not type(expected[field]) or value != expected[field]:
                    issues.add(f"incorrect {field}")
    if case["outcome"] == "refunded" and not saw_refund:
        issues.add("missing refund")
    return issues


def score(cases, traces):
    if not isinstance(traces, dict) or set(traces) != set(cases):
        raise ValueError("trace IDs must match the scenario IDs exactly")
    return {key: check(case, traces[key]) for key, case in cases.items()}


def compare(cases, baseline, candidate):
    old = score(cases, baseline)
    new = score(cases, candidate)
    for name, result in (("baseline", old), ("candidate", new)):
        passed = sum(not failures for failures in result.values())
        print(f"{name}  {passed}/{len(cases)} cases passed")
    regressions = 0
    for key in sorted(cases):
        added = new[key] - old[key]
        regressions += bool(added)
        for label, reasons in (("NEW", added), ("KNOWN", new[key] & old[key]),
                               ("FIXED", old[key] - new[key])):
            if reasons:
                print(f"{label}  {key}  {', '.join(sorted(reasons))}")
    print(f"cases with new failures  {regressions}")
    return int(regressions > 0)


def load(path):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError(f"duplicate JSON key in {path}")
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--baseline", type=Path, default=HERE / "baseline.json")
    args = parser.parse_args()
    try:
        return compare(load(HERE / "cases.json"), load(args.baseline), load(args.candidate))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
