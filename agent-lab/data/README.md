# Expense policy fixtures

Sixteen fictional English and French policy excerpts cover two employers and six expense categories. The 30 hand-written questions split evenly between English and French. Nine have relevant evidence only in the other language. All amounts are integer euro cents for a single receipt.

## How to read the labels

A query consists of `tenant`, `date`, `lang`, `question` and `amount`. Keep `gold` and `expected` outside the retrieval and decision steps. The case ID is for reporting only.

Identify what the employee paid for. A Wi-Fi pass bought on a train belongs to internet access. A train ticket belongs to rail. The gold set contains every document for that expense category in the requested tenant whose validity starts on or before the claim date and ends strictly after it. A null end means no expiry. Language does not restrict evidence. Document order carries no priority.

| Outcome | Cases | Decision rule |
| --- | ---: | --- |
| NO_EVIDENCE | 6 | No in-scope policy applies. |
| CONFLICT | 3 | Active caps disagree, even if the amount falls below or above both. |
| REVIEW | 11 | All active caps agree and the receipt is within the limit, including equality. A person still reviews the claim. |
| DENY | 10 | All active caps agree and the receipt exceeds the limit. The demo rejects the full claim. |

## Useful comparisons

- **q01–q03** hold the taxi question and amount constant. The date or employer changes the outcome. **q04** checks an unrelated expense.
- **q06, q29** test a conflict below both caps and above both caps. **q09–q10** use two sources that agree.
- **q13, q15** repeat a lunch question during a gap in coverage and after a new revision takes effect.
- **q21, q26** describe the purchase without naming the expense category directly. **q30** mentions a hotel while asking about dry cleaning.

An evidence check should compare sets of document IDs separately from the outcome. A system can return the right decision for the wrong reason, especially when it misses a second matching source. These public examples support regression testing. They cannot estimate generalization to unseen policies or real employee requests.
