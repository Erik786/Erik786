"""Replay a synthetic taxi claim with frozen dense scores and in-memory SQLite."""
import argparse

from benchmark import eligible, load, retrieve
from encoder import validate
from gate import Blocked, Gate


def euros(cents):
    return f"EUR {cents // 100}.{cents % 100:02d}"


def review_demo(gate, ticket, evidence, simulate):
    if ticket.decision != "REVIEW":
        raise RuntimeError("q02 no longer qualifies for review")

    def send(sources):
        return gate.deliver(ticket, tenant=ticket.tenant, evidence=sources, amount=ticket.amount)

    def verify_block(label, sources):
        try:
            send(sources)
        except Blocked as error:
            print(f"{label} | BLOCKED ({error})")
        else:
            raise RuntimeError(f"Expected a block during {label}")

    print("\nq02 | Mock delivery")
    verify_block("Before approval", evidence)
    if not simulate:
        print("Awaiting independent review | 0 mock writes")
        return

    gate.approve(ticket, tenant=ticket.tenant, reviewer="demo-reviewer")
    print("Simulated approval by demo-reviewer")
    # Change one cent without changing the policy outcome. Approval must still fail.
    altered = [dict(doc, cap=doc["cap"] + 1) for doc in evidence]
    verify_block("Changed cap (+1 cent)", altered)
    first, replay = send(evidence), send(evidence)
    if not first or replay:
        raise RuntimeError("Expected exactly one mock delivery")
    print("Approved evidence | 1 mock write")
    print("Same event replayed | 0 duplicate writes")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--simulate-approval", action="store_true",
                        help="simulate an independent reviewer and replay the approved event")
    args = parser.parse_args(argv)
    cases = {q["id"]: q for q in load("data/cases.json")}
    docs, cache = load("data/policies.json"), load("scores.json")
    validate(cache, list(cases.values()), docs)
    print("Offline simulation | Synthetic data | Scoped dense retrieval")
    print(cases["q01"]["question"], euros(cases["q01"]["amount"]))
    print("\nCase  Tenant  Date        Decision  Sources and caps")
    with Gate(reviewers={cases["q02"]["tenant"]: {"demo-reviewer"}}) as gate:
        results = {}
        for key in ("q01", "q02", "q03"):
            case = cases[key]
            tenant, day = case["tenant"], case["date"]
            scope = eligible(docs, tenant, day)
            _, evidence = retrieve(case["question"], scope, "dense", cache["scores"][key])
            ticket = gate.submit(tenant, key, "demo-requester", evidence, case["amount"])
            caps = ", ".join(f"{source} {euros(cap)}" for source, cap in ticket.evidence)
            print(f"{key:5} {tenant:7} {day}  {ticket.decision:9} {caps or 'none'}")
            results[key] = (ticket, evidence)
        review_demo(gate, *results["q02"], simulate=args.simulate_approval)


if __name__ == "__main__":
    main()
