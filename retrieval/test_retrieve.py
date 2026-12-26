from datetime import date
import json
import unittest

from retrieve import COLLECTION, retrieve


ROWS = json.loads(COLLECTION.read_text(encoding="utf-8"))
QUESTION = "What is the equipment return deadline?"


def ask(query=QUESTION, workspace="atlas", day="2026-04-01", rows=ROWS):
    return retrieve(rows, workspace, date.fromisoformat(day), query)


class RetrievalTests(unittest.TestCase):
    def test_revision_boundary_and_citation(self):
        old = ask(day="2026-03-31")
        self.assertIn("RET-01 v1 §2.1 [2025-01-01, 2026-04-01)", old)
        self.assertIn("14 calendar days", old)
        current = ask()
        self.assertIn("RET-01 v2 §2.2 [2026-04-01, open)", current)
        self.assertIn("30 jours calendaires", current)
        self.assertNotIn("14 calendar days", current)

    def test_bilingual_normalization(self):
        self.assertEqual(ask("Quel est le délai de retour du matériel ?"), ask())
        self.assertEqual(ask("DELAI de restitution du materiel"), ask())
        self.assertIn("5 business days", ask("Délai de remboursement des frais"))

    def test_same_document_id_different_workspace(self):
        result = ask(workspace="boreal")
        self.assertIn("7 calendar days", result)
        self.assertNotIn("30 jours", result)
        self.assertNotIn("7 calendar days", ask())

    def test_scope_and_dates_checked_before_ranking(self):
        # These out-of-scope rows lack title and body. Ranking them would fail.
        ignored = [{"workspace": "boreal"}, {"workspace": "atlas", "from": "2030-01-01"}]
        self.assertEqual(ask(rows=ignored + ROWS), ask())

    def test_unknown_workspace_reveals_no_sources(self):
        self.assertEqual(ask(workspace="missing"), "ABSTAIN  insufficient evidence")

    def test_no_expired_or_future_fallback(self):
        self.assertIn("insufficient evidence", ask(day="2024-12-31"))
        self.assertIn("insufficient evidence", ask("expense reimbursement", day="2027-01-01"))

    def test_conflict_cites_both_active_sources(self):
        query = "equipment damage reporting deadline"
        self.assertTrue(ask(query, day="2026-01-31").startswith("MATCH"))
        result = ask(query, day="2026-02-01")
        self.assertTrue(result.startswith("ABSTAIN  conflicting durations"))
        self.assertIn("IT-12", result)
        self.assertIn("OPS-08", result)
        self.assertEqual(result, ask(query, rows=reversed(ROWS)))

    def test_conflict_even_if_other_title_does_not_match(self):
        other = dict(ROWS[1], document="RET-03", title="Staff handbook", duration="10 days",
                     excerpt="Return equipment within 10 days.")
        self.assertIn("conflicting durations", ask(rows=ROWS + [other]))

    def test_weak_or_unmatched_terms(self):
        for query in ("", "return return", "damage deadline", "leased equipment return"):
            with self.subTest(query=query):
                self.assertTrue(ask(query).startswith("ABSTAIN"))

    def test_ambiguous_partial_match(self):
        self.assertIn("multiple policies", ask("equipment deadline"))

    def test_partial_match_at_threshold(self):
        self.assertIn("score=2/3", ask("equipment return"))


if __name__ == "__main__":
    unittest.main()
