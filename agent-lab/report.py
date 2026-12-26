"""Generate a reviewable Markdown report. No API, browser or model download."""
import argparse
from pathlib import Path
import sys
import benchmark as b

OUT = Path(__file__).with_name("REPORT.md")
NAMES = {"top1": "BM25 · first hit", "siblings": "BM25 · same rule",
         "glossary": "BM25 · glossary", "dense": "MiniLM", "fusion": "RRF hybrid"}


def euros(cents):
    return f"€{cents // 100}.{cents % 100:02d}"


def refs(ids):
    return ", ".join(f"`{key}`" for key in ids) or "—"


def report():
    cases, docs, cache = b.load("data/cases.json"), b.load("data/policies.json"), b.load("scores.json")
    rows = b.evaluate(cases, docs, cache)
    totals = b.summary(rows)
    lines = [
        "# Can you spot the wrong source?",
        "",
        "30 synthetic receipts · 15 English questions · 15 French questions · 5 retrieval strategies",
        "",
        "The strict check requires both the correct decision and the exact set of applicable sources. "
        "Review means the case can go to a human. No method approves a payment.",
        "",
        "[Methods and limits](README.md) · [Test cases](data/cases.json) · [Policy text](data/policies.json) · [Cosine scores](scores.json)",
        "",
        "| Retriever | Strict / 30 | EN / 15 | FR / 15 | Decision only / 30 | False review | Missed conflict / 3 |",
        "|:--|--:|--:|--:|--:|--:|--:|"
    ]
    for key, s in totals.items():
        lines.append(f"| {NAMES[key]} | **{s['strict']}** | {s['en']} | {s['fr']} | {s['decision_ok']} | "
                     f"{s['false_review']} | {s['missed_conflict']} |")
    lines += ["", "## Where the scores hide a difference", "",
              "BM25 with a glossary and MiniLM each pass 24 cases, with 22 shared passes. Compare [a taxi at the station](#q06), "
              "[a train acronym](#q18), [hotel parking](#q22) and [Wi-Fi on a train](#q26).",
              "",
              "**All five approaches make the same citation error in [q21](#q21).** "
              "A station parking fee is routed to human review under the rail policy. The outcome is correct by coincidence.",
              "",
              "## Inspect any case", ""]
    for i in range(0, len(cases), 10):
        lines += [" · ".join(f"[{q['id']}](#{q['id']})" for q in cases[i:i + 10]), ""]
    for q in cases:
        key = q["id"]
        group = [r for r in rows if r["case"] == key]
        lines += [f"### {key}", "", f"**{q['question']}**", "",
                  f"{q['tenant'].title()} · {q['date']} · {euros(q['amount'])} · {q['lang'].upper()}",
                  "", "<details>", "<summary>Reveal the expected decision and compare five traces</summary>", "",
                  f"Expected **{q['expected']}** with {refs(q['gold'])}.", "",
                  "| Method | Top hit | Evidence used | Outcome | Strict |", "|:--|:--|:--|:--|:--|"]
        for r in group:
            mark = "Pass" if r["strict"] else "**Miss**"
            lines.append(f"| {NAMES[r['method']]} | {refs(r['ranked'][:1])} | {refs(r['cited'])} | "
                         f"{r['decision']} | {mark} |")
        lines += ["", "**Sources cited or expected**", ""]
        cited = set(q["gold"]).union(*(r["cited"] for r in group))
        active = b.eligible(docs, q["tenant"], q["date"])
        for d in sorted(active, key=lambda doc: doc["id"]):
            if d["id"] in cited:
                score = cache["scores"][key][d["id"]]
                lines.append(f"- `{d['id']}` · {d['lang'].upper()} · cosine {score:.3f} · {d['text']}")
        if not cited:
            lines.append("No source was cited or expected.")
        lines += ["", "[Back to the index](#inspect-any-case)", "", "</details>", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if REPORT.md differs from the replay")
    if parser.parse_args().check:
        if report() != OUT.read_text(encoding="utf-8"):
            sys.exit("Stale REPORT.md. Run python3 report.py")
        print("REPORT.md matches the replay.")
    else:
        OUT.write_text(report(), encoding="utf-8")
