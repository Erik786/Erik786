"""Measure exact evidence and downstream decisions independently."""
import argparse
from collections import Counter
import datetime as dt
import json
import math
from pathlib import Path
import re
import unicodedata

from gate import decide
from encoder import validate

ROOT = Path(__file__).resolve().parent
MODES = ("top1", "siblings", "glossary")
VECTOR_MODES = ("dense", "fusion")
MIN_COSINE = 0.40
RRF_K = 60
STOP = set("""
a ai au aux can ce ces cet cette charge claim covered d dans de des du during en est et etre
expense frais for i il in is it je l la le les limite ma may me mes mon my of on ou par plafond
pour puis que qui receipt recu remboursable remboursement submit t the this to un une within
""".split())
# Domain vocabulary, not a document lookup. No tenant, dates, caps or IDs.
LEXICON = {
    "taxi": "cab cabs taxi taxis",
    "hotel": "hotel hotels lodging accommodation nuit nuitee sejour hebergement",
    "meal": "meal meals breakfast lunch dinner repas dejeuner diner restaurant",
    "rail": "rail railway train trains tgv",
    "parking": "parking parkings stationnement",
    "internet": "internet wifi broadband",
}
ALIASES = {s: token for token, words in LEXICON.items() for s in words.split()}


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def tokenize(text, expand=False):
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\bwi[- ]fi\b", "wifi", text)
    words = [w for w in re.findall("[a-z]+", text) if w not in STOP]
    return [ALIASES.get(w, w) for w in words] if expand else words


def eligible(docs, tenant, day):
    when = dt.date.fromisoformat(day)
    return [d for d in docs if d["tenant"] == tenant
            and dt.date.fromisoformat(d["start"]) <= when
            and (d["end"] is None or when < dt.date.fromisoformat(d["end"]))]


def bm25(query, docs, expand=False):
    # Rebuild IDF per scoped corpus. No ineligible record influences statistics.
    terms = set(tokenize(query, expand))
    freq = {d["id"]: Counter(tokenize(d["title"] + " " + d["text"], expand)) for d in docs}
    n = len(freq)
    avg = sum(sum(f.values()) for f in freq.values()) / n if n else 0
    scores = dict.fromkeys(freq, 0.0)
    if not avg:
        return scores
    for term in sorted(terms):
        df = sum(term in f for f in freq.values())
        idf = math.log1p((n - df + .5) / (df + .5))
        for key, f in freq.items():
            tf = f[term]
            norm = 1.2 * (1 - .75 + .75 * sum(f.values()) / avg)
            scores[key] += idf * tf * 2.2 / (tf + norm)
    return scores


def rank(scores):
    return sorted(scores, key=lambda key: (-scores[key], key))


def retrieve(question, scope, mode, similarities=None):
    """Return ranked hits and the expanded evidence. No expected labels enter this function."""
    if mode not in MODES + VECTOR_MODES:
        raise ValueError(f"Unknown strategy {mode}")
    by_id = {d["id"]: d for d in scope}
    if len(scope) != len(by_id):
        raise ValueError("Duplicate policy ID")
    lexical = bm25(question, scope, expand=mode == "glossary")
    scores = {k: v for k, v in lexical.items() if v > 0}
    if mode in VECTOR_MODES:
        if similarities is None or set(similarities) != by_id.keys():
            raise ValueError("Similarity cache does not match scoped documents")
        if any(not math.isfinite(v) or abs(v) > 1 for v in similarities.values()):
            raise ValueError("Invalid cosine")
        semantic = {k: v for k, v in similarities.items() if v >= MIN_COSINE}
        if mode == "dense":
            scores = semantic
        else:
            fused = Counter()
            for channel in (scores, semantic):
                for i, key in enumerate(rank(channel), start=1):
                    fused[key] += 1 / (RRF_K + i)
            scores = fused
    order = rank(scores)
    evidence = []
    if order:
        top = by_id[order[0]]
        evidence = [top] if mode == "top1" else [doc for doc in scope if doc["rule"] == top["rule"]]
    return order, sorted(evidence, key=lambda d: d["id"])


def evaluate(cases, docs, cache=None):
    if cache is not None:
        validate(cache, cases, docs)
    methods = MODES + (VECTOR_MODES if cache is not None else ())
    rows = []
    for case in cases:
        scope = eligible(docs, case["tenant"], case["date"])
        sims = None if cache is None else cache["scores"][case["id"]]
        for mode in methods:
            order, evidence = retrieve(case["question"], scope, mode, sims)
            result = decide(evidence, case["amount"])
            ids = [d["id"] for d in evidence]
            # Read labels only after both predictions have been made.
            support = ids == sorted(case["gold"])
            correct = result == case["expected"]
            rows.append(dict(case=case["id"], method=mode, lang=case["lang"], ranked=order,
                             cited=ids, decision=result, evidence_ok=support, decision_ok=correct,
                             strict=correct and support, unsupported=correct and not support,
                             false_review=result == "REVIEW" and case["expected"] != "REVIEW",
                             missed_conflict=case["expected"] == "CONFLICT" and result != "CONFLICT"))
    return rows


def summary(rows):
    groups = {}
    for method in dict.fromkeys(row["method"] for row in rows):
        group = [row for row in rows if row["method"] == method]
        counts = {k: sum(row[k] for row in group) for k in (
            "strict", "evidence_ok", "decision_ok", "unsupported", "false_review", "missed_conflict")}
        counts["n"] = len(group)
        for lang in ("en", "fr"):
            counts[lang] = sum(r["strict"] for r in group if r["lang"] == lang)
        groups[method] = counts
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", type=Path, help="frozen cosine matrix from encoder.py")
    parser.add_argument("--case", help="inspect one case by ID")
    parser.add_argument("--json", action="store_true", help="output all predictions and totals")
    args = parser.parse_args()
    cache = json.loads(args.scores.read_text(encoding="utf-8")) if args.scores else None
    cases = load("data/cases.json")
    rows = evaluate(cases, load("data/policies.json"), cache)
    if args.case:
        rows = [r for r in rows if r["case"] == args.case]
        if not rows:
            parser.error("unknown case")
    if args.json:
        print(json.dumps({"summary": summary(rows), "predictions": rows}, indent=2))
    elif args.case:
        print(json.dumps(next(q for q in cases if q["id"] == args.case), ensure_ascii=False))
        for row in rows:
            print(f"{row['method']:10} {row['decision']:12} {', '.join(row['cited']) or 'none'}")
    else:
        print("method      n   exact   outcome   incomplete*   false review   missed conflict")
        for mode, s in summary(rows).items():
            print(f"{mode:10} {s['n']:2} {s['strict']:7} {s['decision_ok']:9} {s['unsupported']:13}"
                  f" {s['false_review']:14} {s['missed_conflict']:17}")
        print("* Correct decision, incorrect or incomplete set of sources.")


if __name__ == "__main__":
    main()
