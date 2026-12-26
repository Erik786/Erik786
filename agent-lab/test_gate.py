import sqlite3
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from gate import Blocked, Gate, decide


RULES = [{"id": "travel-v2", "cap": 5000}, {"id": 17, "cap": 5000}]
ROLES = {"acme": {"alex", "lee"}, "beta": {"sam"}}


class DecisionTests(unittest.TestCase):
    def test_decisions(self):
        self.assertEqual(decide([], 1), "NO_EVIDENCE")
        self.assertEqual(decide(RULES, 5000), "REVIEW")
        self.assertEqual(decide(RULES, 5001), "DENY")
        self.assertEqual(decide([{"id": 0, "cap": 0}], 0), "REVIEW")
        mixed = RULES + [{"id": "third", "cap": 100}]
        for amount in (10, 500, 6000):
            self.assertEqual(decide(mixed, amount), "CONFLICT")

    def test_invalid_inputs_are_not_approvable(self):
        for bad in (None, True, 4.2, "50", -1):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    decide(RULES, bad)
                with self.assertRaises(ValueError):
                    decide([{"id": "x", "cap": bad}], 1)
        for malformed in ({}, {"id": "", "cap": 5}, {"id": False, "cap": 1}):
            with self.assertRaises(ValueError):
                decide([malformed], 1)


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.now = 100
        self.gate = self.enterContext(Gate(reviewers=ROLES, ttl=10, clock=lambda: self.now))
        self.ticket = self.gate.submit("acme", "evt-7", "alex", RULES, 4200)

    def send(self, ticket, tenant="acme", evidence=RULES, amount=4200):
        return self.gate.deliver(ticket, tenant=tenant, evidence=evidence, amount=amount)

    def approve(self, ticket):
        self.gate.approve(ticket, tenant="acme", reviewer="lee")

    def test_review_is_not_approval(self):
        with self.assertRaises(Blocked):
            self.send(self.ticket)
        for tenant, reviewer in [("acme", "alex"), ("acme", "sam"), ("beta", "sam")]:
            with self.subTest(tenant=tenant, reviewer=reviewer), self.assertRaises(Blocked):
                self.gate.approve(self.ticket, tenant=tenant, reviewer=reviewer)
        with self.assertRaises(Blocked):
            self.send(self.ticket)

    def test_same_id_other_tenant_and_event_are_independent(self):
        other = self.gate.submit("beta", "evt-7", "alex", RULES, 4200)
        another = self.gate.submit("acme", "evt-8", "alex", RULES, 4200)
        self.approve(self.ticket)
        for ticket in (other, another):
            with self.assertRaises(Blocked):
                self.send(ticket, tenant=ticket.tenant)
        self.gate.approve(other, tenant="beta", reviewer="sam")
        with self.assertRaises(Blocked):
            self.send(self.ticket, tenant="beta")
        self.assertTrue(self.send(other, tenant="beta"))
        self.assertTrue(self.send(self.ticket))

    def test_review_cannot_override_policy(self):
        for evidence in ([], [{"id": "x", "cap": 1}], RULES + [{"id": "y", "cap": 6000}]):
            ticket = self.gate.submit("acme", "evt-7", "alex", evidence, 4200)
            with self.assertRaises(Blocked):
                self.approve(ticket)
            with self.assertRaises(Blocked):
                self.approve(replace(ticket, decision="REVIEW"))

    def test_snapshot_rejects_drift_but_ignores_ranking(self):
        self.approve(self.ticket)
        for change in ({"amount": 4201}, {"evidence": RULES[:1]},
                       {"evidence": [dict(x, cap=5100) for x in RULES]},
                       {"evidence": [RULES[0], {"id": "17", "cap": 5000}]}):
            with self.subTest(change=change), self.assertRaises(Blocked):
                self.send(self.ticket, **change)
        with self.assertRaises(Blocked):
            self.send(replace(self.ticket, amount=1), amount=1)
        reranked = [dict(x, score=0.8) for x in reversed(RULES)]
        self.assertTrue(self.send(self.ticket, evidence=reranked))
        self.assertFalse(self.send(self.ticket))

    def test_superseded_revision_stays_invalid_after_reversion(self):
        self.approve(self.ticket)
        self.gate.submit("acme", "evt-7", "alex", RULES, 9000)
        current = self.gate.submit("acme", "evt-7", "alex", RULES, 4200)
        self.assertEqual(current.revision, 3)
        with self.assertRaises(Blocked):
            self.approve(self.ticket)
        with self.assertRaises(Blocked):
            self.send(current)
        self.approve(current)
        with self.assertRaises(Blocked):
            self.send(self.ticket)
        self.assertTrue(self.send(current))

    def test_approval_expires_even_after_retries(self):
        self.approve(self.ticket)
        self.now += 9
        self.approve(self.ticket)
        self.now += 1
        with self.assertRaises(Blocked):
            self.send(self.ticket)
        self.approve(self.ticket)
        self.assertTrue(self.send(self.ticket))

    def test_restart_role_revocation_and_idempotent_delivery(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=Path(__file__).parent))
        path = Path(folder) / "mock.db"
        with Gate(path, reviewers=ROLES, clock=lambda: 0) as first:
            t = first.submit("acme", "evt-7", "alex", RULES, 4200)
            first.approve(t, tenant="acme", reviewer="lee")
        args = dict(tenant="acme", evidence=RULES, amount=4200)
        with Gate(path, reviewers={}, clock=lambda: 1) as revoked:
            with self.assertRaises(Blocked):
                revoked.deliver(t, **args)
        for expected in [True, False]:
            with Gate(path, reviewers=ROLES, clock=lambda: 2) as reopened:
                self.assertEqual(t, reopened.submit("acme", "evt-7", "alex", RULES, 4200))
                self.assertIs(reopened.deliver(t, **args), expected)
                with self.assertRaises(Blocked):
                    reopened.submit("acme", "evt-7", "alex", RULES, 4000)
        db = sqlite3.connect(path)
        try:
            self.assertEqual(db.execute("SELECT reviewer FROM deliveries").fetchall(), [("lee",)])
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
