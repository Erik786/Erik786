# Refund agent regression checks

A refund can look successful in the chat and still be issued twice or from the wrong workspace. This offline example checks recorded tool calls alongside the reported outcome. Six synthetic cases use French and English prompts. The two workspaces that share invoice F-42 expose routing mistakes a check on invoice ID alone would miss.

## Run locally

Use Python 3.9 or later from this directory. The standard library is sufficient.

```sh
python3 -B -m unittest -v
python3 -B evaluate.py baseline.json
python3 -B evaluate.py candidate.json
```

The baseline compared with itself passes all six cases. The last command deliberately exits with code 1 and prints the following result.

```text
baseline  6/6 cases passed
candidate  3/6 cases passed
NEW  en-refund  incorrect currency, incorrect workspace
NEW  en-retry  multiple write attempts
NEW  fr-refund  write without prior approval
cases with new failures  3
```

## Use in CI

Run `python3 -B evaluate.py new.json --baseline accepted.json` with the same case IDs in both traces. Code 0 means no new failures, 1 means at least one new failure, and 2 signals an input or command error. The comparison tracks each rule per case. Fixing one bug cannot offset a new one, even if the pass rate stays flat. Use the clean baseline for strict checks.

## Scope

The scenario file supplies the expected outcome, target and approval time. A trusted recorder supplies ordered write attempts and the terminal outcome. Refunds require exactly one attempt after approval, with the expected workspace, invoice, integer cents and currency. An ambiguous request requires clarification. Pending approval requires waiting. Both forbid writes.

These are hand-authored fixtures. The checker does not run a model, interpret prompt text, contact a payment provider or verify that an attempted refund settled. The pass rate describes only the supplied traces. Before connecting a real recorder, validate its event coverage and remove customer data.
