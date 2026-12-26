from collections import Counter
import unittest

import benchmark as b
from gate import decide


CASES = b.load("data/cases.json")
DOCS = b.load("data/policies.json")
CACHE = b.load("scores.json")


class RetrievalTests(unittest.TestCase):
    def test_reference_labels(self):
        self.assertEqual(Counter(q["lang"] for q in CASES), {"fr": 15, "en": 15})
        for q in CASES:
            with self.subTest(case=q["id"]):
                scope = b.eligible(DOCS, q["tenant"], q["date"])
                relevant = [d for d in scope if d["id"] in q["gold"]]
                self.assertCountEqual([d["id"] for d in relevant], q["gold"])
                if relevant:
                    self.assertEqual(relevant, [d for d in scope if d["rule"] == relevant[0]["rule"]])
                self.assertEqual(decide(relevant, q["amount"]), q["expected"])

    def test_retrieval_cannot_read_the_answer_key(self):
        scrambled = [dict(q, expected="wrong", gold=[]) for q in CASES]
        actual = b.evaluate(scrambled, DOCS, CACHE)
        for r, s in zip(actual, b.evaluate(CASES, DOCS, CACHE), strict=True):
            for field in ("ranked", "cited", "decision"):
                self.assertEqual(r[field], s[field])

    def test_text_or_scope_changes_invalidate_cache(self):
        for key in ("question", "tenant", "date"):
            with self.assertRaisesRegex(ValueError, "Stale"):
                b.evaluate([dict(CASES[0], **{key: "changed"}), *CASES[1:]], DOCS, CACHE)
        with self.assertRaisesRegex(ValueError, "Stale"):
            b.evaluate(CASES, [dict(DOCS[0], text="changed"), *DOCS[1:]], CACHE)

    def test_other_workspace_never_influences_idf_or_ranking(self):
        extra = {"tenant": "external"}
        self.assertEqual(b.evaluate(CASES, DOCS), b.evaluate(CASES, DOCS + [extra]))

    def test_inclusive_start_exclusive_end(self):
        for day, expected in (("2026-02-28", ["AT-TX-v1"]), ("2026-03-01", ["AT-TX-v2"]),
                              ("2026-04-01", ["AT-TX-v2", "AT-MOB-v1"]), ("2026-06-01", ["AT-TX-v2"])):
            self.assertCountEqual([d["id"] for d in b.eligible(DOCS, "atlas", day)
                                   if d["rule"] == "taxi"], expected)

    def test_order_invariance(self):
        self.assertEqual(b.evaluate(CASES, DOCS, CACHE), b.evaluate(CASES, DOCS[::-1], CACHE))

    def test_malformed_similarities_fail_closed(self):
        for scores in (None, {}, {"missing": .9}, {"one": float("nan")}, {"one": 1.01}):
            with self.assertRaises(ValueError):
                b.retrieve("trip", [dict(DOCS[0], id="one")], "dense", scores)

    def test_empty_scope_and_abstention(self):
        for mode in b.MODES + b.VECTOR_MODES:
            self.assertEqual(b.retrieve("travel", [], mode, {}), ([], []))
        self.assertEqual(b.retrieve("x", DOCS[:1], "dense", {DOCS[0]["id"]: .3999}), ([], []))

    def test_correct_label_with_wrong_source_is_a_failure(self):
        rows = [r for r in b.evaluate(CASES, DOCS, CACHE) if r["case"] == "q21"]
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertTrue(row["decision_ok"])
            self.assertFalse(row["strict"])
            self.assertTrue(row["unsupported"])

    def test_replay_comparison(self):
        results = b.summary(b.evaluate(CASES, DOCS, CACHE))
        counts = {k: (v["strict"], v["false_review"], v["missed_conflict"]) for k, v in results.items()}
        self.assertEqual(counts, {"top1": (14, 4, 3), "siblings": (18, 4, 1),
                                  "glossary": (24, 2, 2), "dense": (24, 4, 1), "fusion": (24, 4, 1)})


if __name__ == "__main__":
    unittest.main()
