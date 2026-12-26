import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

from delivery import Request, acknowledge, claim, deliver, initialize, submit, transaction


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "source.db"
        self.crm = Path(folder.name) / "crm.db"
        initialize(self.source, self.crm)
        self.request = Request("north", "evt-17", "Open a support case")

    def count(self, database, table):
        with transaction(database) as db:
            return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def test_write_and_outbox_share_a_commit(self):
        with transaction(self.source) as db:
            db.execute("""CREATE TRIGGER reject_outbox BEFORE INSERT ON outbox
                          BEGIN SELECT RAISE(ABORT, 'outbox unavailable'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "unavailable"):
            submit(self.source, self.request)
        self.assertEqual(self.count(self.source, "requests"), 0)

    def test_two_workers_race_to_submit_then_claim(self):
        ready = Barrier(2)

        def compete(_):
            ready.wait(timeout=5)
            created = submit(self.source, self.request)
            ready.wait(timeout=5)
            return created, claim(self.source, now=0)

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(compete, range(2)))
        self.assertEqual(sum(created for created, _ in outcomes), 1)
        self.assertEqual(sum(job is not None for _, job in outcomes), 1)

    def test_crash_after_remote_commit_and_stale_ack(self):
        submit(self.source, self.request)
        first = claim(self.source, now=0)
        self.assertTrue(deliver(self.crm, first))
        self.assertIsNone(claim(self.source, now=29))
        retry = claim(self.source, now=30)
        self.assertFalse(acknowledge(self.source, first))
        self.assertFalse(deliver(self.crm, retry))
        self.assertTrue(acknowledge(self.source, retry))
        self.assertFalse(acknowledge(self.source, retry))
        self.assertFalse(submit(self.source, self.request))
        self.assertIsNone(claim(self.source, now=99))
        self.assertEqual(self.count(self.crm, "tickets"), 1)

    def test_same_id_is_scoped_to_workspace(self):
        for workspace in ("north", "south"):
            submit(self.source, Request(workspace, "evt-17", "Open a case"))
            job = claim(self.source, now=1)
            self.assertTrue(deliver(self.crm, job))
            self.assertTrue(acknowledge(self.source, job))
        self.assertEqual(self.count(self.crm, "tickets"), 2)

    def test_changed_payload_is_a_conflict(self):
        submit(self.source, self.request)
        with self.assertRaisesRegex(ValueError, "another payload"):
            submit(self.source, Request("north", "evt-17", "Different title"))

    def test_conflicting_destination_is_not_acknowledged(self):
        submit(self.source, self.request)
        with transaction(self.crm) as db:
            db.execute("INSERT INTO tickets VALUES ('north', 'evt-17', 'Different title')")
        with self.assertRaisesRegex(ValueError, "conflicting data"):
            deliver(self.crm, claim(self.source, now=0))
        self.assertEqual(claim(self.source, now=30).attempt, 2)

    def test_empty_event_id_and_invalid_lease(self):
        with self.assertRaises(ValueError):
            Request("north", " ", "Open a case")
        with self.assertRaises(ValueError):
            claim(self.source, now=0, lease=0)
