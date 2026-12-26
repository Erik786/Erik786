# Which policy applied on that date?

Two workspaces use the same equipment policy ID. Atlas changed its return deadline from 14 to 30 days on 1 April 2026. Boreal allows 7 days. This example retrieves the applicable source text, preserves its original language and shows why it was selected.

## Try it

Run from this directory with Python 3.10 or later. All six policy excerpts are synthetic. No external packages, credentials or network access are needed.

```sh
python3 -B -m unittest -v
python3 -B retrieve.py --workspace atlas --as-of 2026-04-01 "What is the equipment return deadline?"
```

```text
MATCH  score=1  terms=deadline, equipment, return
RET-01 v2 §2.2 [2026-04-01, open)  Le matériel doit être restitué dans les 30 jours calendaires suivant le dernier jour travaillé.
```

Change the date to `2026-03-31` to see the older English version. Try a question where two active documents disagree.

```sh
python3 -B retrieve.py --workspace atlas --as-of 2026-04-01 "Délai de signalement des dommages au matériel"
```

```text
ABSTAIN  conflicting durations
IT-12 v1 §3 [2026-01-01, open)  Report equipment damage within 24 hours of discovery.
OPS-08 v4 §1.3 [2026-02-01, open)  Les dommages au matériel doivent être signalés dans les 48 heures suivant leur découverte.
```

The CLI exits with 0 for a match, 1 for an abstention and 2 for invalid command arguments.

## How a match is decided

1. Filter by exact workspace and effective date before scoring. The start date is inclusive and the end date exclusive. An open end has no expiry.
2. Normalize accents and map a small French and English vocabulary to shared terms. Keep unknown qualifiers. Require at least two distinct terms and full coverage of the query by a policy title.
3. Score each candidate by the fraction of its distinct title terms present in the query. The best score must reach two thirds. An exact match takes precedence. If multiple rules share an exact match, or multiple rules fit a partial query, abstain.
4. Check every active record for the selected rule, including records with unrelated titles. If their recorded durations disagree, show the conflicting sources and abstain. Otherwise quote the highest-scoring sources with document, version, section and validity dates.

## Limits

This is a lexical retrieval example with curated rule IDs and durations. It neither runs a language model nor infers contradictions from prose. The score measures title coverage. A query outside the vocabulary may fail to match.

The CLI trusts its workspace argument and reads a shared local fixture. In a deployed service, derive scope from an authenticated identity and enforce it in the document store before loading records.
