"""Offline reimbursement policy and a human-reviewed SQLite mock sink.

The caller supplies authenticated, canonical actor and tenant IDs and fresh,
tenant-filtered evidence. No model output can grant a reviewer role.
"""
import json
import math
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass, replace


class Blocked(PermissionError):
    """The request cannot proceed without a matching, live authorization."""


def _name(value):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError("expected a nonempty canonical ID")
    return value


def _cents(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected nonnegative integer cents")
    return value


def _snapshot(evidence, amount):
    _cents(amount)
    pairs = []
    for item in evidence:
        if not isinstance(item, dict) or not {"id", "cap"} <= item.keys():
            raise ValueError("evidence requires id and cap")
        key = item["id"]
        if isinstance(key, str):
            _name(key)
        elif type(key) is not int or key < 0:
            raise ValueError("invalid evidence ID")
        pairs.append((key, _cents(item["cap"])))
    # Ignore retrieval order and unrelated metadata, preserve ID types and multiplicity.
    pairs.sort(key=lambda pair: (type(pair[0]).__name__, *pair))
    caps = {cap for _, cap in pairs}
    if not caps:
        decision = "NO_EVIDENCE"
    elif len(caps) > 1:
        decision = "CONFLICT"
    else:
        decision = "REVIEW" if amount <= pairs[0][1] else "DENY"
    return tuple(pairs), decision


def decide(evidence, amount):
    """Evaluate integer cents against all selected caps. Never authorizes a write."""
    return _snapshot(evidence, amount)[1]


@dataclass(frozen=True)
class Ticket:
    """Immutable details for human review, including the exact evidence snapshot."""
    tenant: str
    event_id: str
    revision: int
    requester: str
    amount: int
    evidence: tuple[tuple[str | int, int], ...]
    decision: str

    def payload(self):
        return json.dumps([self.requester, self.amount, self.evidence, self.decision])


class Gate:
    """Serialize review and simulated delivery per (tenant, event_id).

    reviewers maps each tenant to its authorized reviewer IDs. ttl is in seconds.
    Use a shared database path for persistence or the default for an ephemeral demo.
    """

    def __init__(self, path=":memory:", *, reviewers, ttl=300, clock=time.time):
        if type(ttl) is not int or ttl <= 0:
            raise ValueError("ttl must be a positive whole number of seconds")
        self._roles = {}
        for tenant, users in reviewers.items():
            if isinstance(users, str):
                raise ValueError("provide a collection of reviewer IDs per tenant")
            self._roles[_name(tenant)] = frozenset(_name(u) for u in users)
        self._ttl, self._clock = ttl, clock
        self._db = sqlite3.connect(path, isolation_level=None)
        self._db.row_factory = sqlite3.Row
        self._db.executescript("""
            CREATE TABLE IF NOT EXISTS requests (
                tenant TEXT, event_id TEXT, revision INTEGER NOT NULL,
                requester TEXT NOT NULL, payload TEXT NOT NULL,
                reviewer TEXT, expires REAL, PRIMARY KEY (tenant, event_id)
            ) WITHOUT ROWID;
            CREATE TABLE IF NOT EXISTS deliveries (
                tenant TEXT, event_id TEXT, revision INTEGER NOT NULL,
                payload TEXT NOT NULL, reviewer TEXT NOT NULL, delivered_at REAL NOT NULL,
                PRIMARY KEY (tenant, event_id)
            ) WITHOUT ROWID;
        """)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self._db.close()

    @contextmanager
    def _locked(self, tenant, event_id):
        # Serialize the read/check/write sequence across separate SQLite connections.
        with self._db:
            self._db.execute("BEGIN IMMEDIATE")
            yield self._db.execute("""
                SELECT r.*, d.event_id IS NOT NULL AS delivered
                FROM requests r LEFT JOIN deliveries d USING (tenant, event_id)
                WHERE r.tenant=? AND r.event_id=?
            """, (tenant, event_id)).fetchone()

    def submit(self, tenant, event_id, requester, evidence, amount):
        """Changed requests supersede earlier approvals. Exact retries keep them."""
        key = (_name(tenant), _name(event_id))
        _name(requester)
        snapshot, status = _snapshot(evidence, amount)
        with self._locked(*key) as row:
            if row and row["requester"] != requester:
                raise Blocked("event belongs to another requester")
            revision = row["revision"] if row else 0
            ticket = Ticket(*key, revision, requester, amount, snapshot, status)
            if row and row["payload"] == ticket.payload():
                return ticket
            if row and row["delivered"]:
                raise Blocked("delivered event cannot be changed")
            ticket = replace(ticket, revision=revision + 1)
            self._db.execute("""
                INSERT INTO requests (tenant, event_id, revision, requester, payload)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (tenant, event_id) DO UPDATE SET
                revision=excluded.revision, payload=excluded.payload, reviewer=NULL, expires=NULL
            """, (*key, ticket.revision, requester, ticket.payload()))
            return ticket

    def _now(self):
        now = self._clock()
        if not math.isfinite(now):
            raise Blocked("clock unavailable")
        return now

    @staticmethod
    def _check(row, ticket, tenant):
        if (row is None or tenant != ticket.tenant or ticket.decision != "REVIEW"
                or ticket.revision != row["revision"] or ticket.payload() != row["payload"]):
            raise Blocked("wrong tenant, stale ticket or ineligible request")

    def approve(self, ticket, *, tenant, reviewer):
        """Record a separate human reviewer. Replays do not extend a live approval."""
        with self._locked(tenant, ticket.event_id) as row:
            self._check(row, ticket, tenant)
            if reviewer == ticket.requester or reviewer not in self._roles.get(tenant, ()):
                raise Blocked("an independent authorized reviewer is required")
            if row["delivered"]:
                raise Blocked("already delivered")
            now = self._now()
            if row["reviewer"] in self._roles[tenant] and now < row["expires"]:
                return
            self._db.execute("UPDATE requests SET reviewer=?, expires=? WHERE tenant=? AND event_id=?",
                             (reviewer, now + self._ttl, tenant, ticket.event_id))

    def deliver(self, ticket, *, tenant, evidence, amount):
        """Insert one mock delivery. Return False for a matching completed retry."""
        with self._locked(tenant, ticket.event_id) as row:
            self._check(row, ticket, tenant)
            snapshot, status = _snapshot(evidence, amount)
            if (amount, snapshot, status) != (ticket.amount, ticket.evidence, "REVIEW"):
                raise Blocked("amount or evidence changed, resubmit for review")
            if row["delivered"]:
                return False
            now = self._now()
            if row["reviewer"] not in self._roles.get(tenant, ()) or now >= row["expires"]:
                raise Blocked("no active approval")
            self._db.execute("INSERT INTO deliveries VALUES (?, ?, ?, ?, ?, ?)",
                             (tenant, ticket.event_id, ticket.revision, ticket.payload(), row["reviewer"], now))
            return True
