"""Find a dated policy excerpt in a synthetic bilingual document collection."""

import argparse
from datetime import date
from fractions import Fraction
import json
from pathlib import Path
import re
import sys
import unicodedata


COLLECTION = Path(__file__).with_name("policies.json")
VOCABULARY = {
    "deadline": "deadline delay window period delai duree",
    "equipment": "equipment hardware materiel equipement",
    "return": "return returning returns retour restitution rendre restituer",
    "damage": "damage damages dommage dommages casse",
    "report": "report reporting signalement signaler",
    "expense": "expense expenses frais depenses",
    "reimbursement": "reimbursement remboursement reimbursed",
}
ALIASES = {word: label for label, words in VOCABULARY.items() for word in words.split()}
STOP = set("the what is for of to a an our my quel quelle est le la les l du des au de d pour un une".split())
MIN_SCORE = Fraction(2, 3)


def terms(text):
    folded = unicodedata.normalize("NFD", text.casefold())
    tokens = re.findall(r"\w+", "".join(c for c in folded if not unicodedata.combining(c)))
    return {ALIASES.get(word, word) for word in tokens if word not in STOP}


def eligible(records, workspace, as_of):
    """Filter before reading titles, building scores or returning diagnostics."""
    for row in records:
        if row["workspace"] != workspace:
            continue
        if date.fromisoformat(row["from"]) > as_of:
            continue
        if row["until"] and as_of >= date.fromisoformat(row["until"]):
            continue
        yield row


def evidence(row):
    end = row["until"] or "open"
    source = f'{row["document"]} v{row["version"]} §{row["section"]}'
    return f'{source} [{row["from"]}, {end})  {row["excerpt"]}'


def retrieve(records, workspace, as_of, query):
    wanted = terms(query)
    if len(wanted) < 2:
        return "ABSTAIN  need at least two distinct terms"

    # Every substantive query term must match. A qualifier like "leased"
    # cannot silently disappear from the question.
    active = list(eligible(records, workspace, as_of))
    ranked = []
    for row in active:
        title = terms(row["title"])
        if wanted <= title:
            score = Fraction(len(wanted), len(title))
            ranked.append((score, row))
    if not ranked or max(score for score, _ in ranked) < MIN_SCORE:
        return "ABSTAIN  insufficient evidence"

    ranked.sort(key=lambda pair: (-pair[0], pair[1]["document"], pair[1]["version"]))
    best = ranked[0][0]
    leaders = [row for score, row in ranked if score == best]
    if best < 1 and len({row["rule"] for _, row in ranked}) > 1:
        return "ABSTAIN  multiple policies match"
    if len({row["rule"] for row in leaders}) > 1:
        return "ABSTAIN  multiple policies match"

    # Conflict checks use the rule ID even when a title uses different words.
    rule = leaders[0]["rule"]
    relevant = sorted((row for row in active if row["rule"] == rule),
                      key=lambda row: (row["document"], row["version"]))
    if len({row["duration"] for row in relevant}) > 1:
        return "ABSTAIN  conflicting durations\n" + "\n".join(map(evidence, relevant))
    matched = ", ".join(sorted(wanted))
    return f"MATCH  score={best}  terms={matched}\n" + "\n".join(map(evidence, leaders))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, help="synthetic workspace ID")
    parser.add_argument("--as-of", required=True, type=date.fromisoformat, metavar="YYYY-MM-DD")
    parser.add_argument("query")
    args = parser.parse_args()
    records = json.loads(COLLECTION.read_text(encoding="utf-8"))
    result = retrieve(records, args.workspace, args.as_of, args.query)
    print(result)
    return 0 if result.startswith("MATCH") else 1


if __name__ == "__main__":
    sys.exit(main())
