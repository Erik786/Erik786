"""Transactional outbox and a separate, idempotent stand-in for a CRM."""
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path


@contextmanager
def transaction(path: Path) -> Iterator[sqlite3.Connection]:
    """Serialize claims locally. Never keep this lock while calling another service."""
    db = sqlite3.connect(path, isolation_level=None, timeout=5)
    try:
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


@dataclass(frozen=True)
class Request:
    workspace: str
    event_id: str
    title: str

    def __post_init__(self):
        if not all(isinstance(s, str) and s.strip() for s in self.fields):
            raise ValueError("workspace, event ID and title are required")

    @property
    def fields(self):
        return self.workspace, self.event_id, self.title


@dataclass(frozen=True)
class Claim:
    request: Request
    attempt: int


def initialize(source: Path, crm: Path) -> None:
    with transaction(source) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS requests (
            workspace TEXT, event_id TEXT, title TEXT NOT NULL,
            PRIMARY KEY (workspace, event_id)) WITHOUT ROWID""")
        db.execute("""CREATE TABLE IF NOT EXISTS outbox (
            workspace TEXT, event_id TEXT, attempt INTEGER NOT NULL DEFAULT 0,
            available_at INTEGER NOT NULL DEFAULT 0, delivered INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (workspace, event_id)) WITHOUT ROWID""")
    with transaction(crm) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS tickets (
            workspace TEXT, event_id TEXT, title TEXT NOT NULL,
            PRIMARY KEY (workspace, event_id)) WITHOUT ROWID""")


def submit(source: Path, request: Request) -> bool:
    """Persist the business request and delivery intent in one commit."""
    with transaction(source) as db:
        prior = db.execute(
            "SELECT title FROM requests WHERE workspace=? AND event_id=?",
            request.fields[:2],
        ).fetchone()
        if prior is not None:
            if prior[0] != request.title:
                raise ValueError("the event ID is already bound to another payload")
            return False
        db.execute("INSERT INTO requests VALUES (?, ?, ?)", request.fields)
        db.execute("INSERT INTO outbox (workspace, event_id) VALUES (?, ?)", request.fields[:2])
        return True


def claim(source: Path, now: int, lease: int = 30) -> Claim | None:
    """Claim the next due request. The caller supplies the clock in seconds."""
    if lease <= 0:
        raise ValueError("lease duration must be positive")
    with transaction(source) as db:
        row = db.execute(
            """SELECT workspace, event_id, title, attempt FROM outbox
               JOIN requests USING (workspace, event_id)
               WHERE delivered=0 AND available_at<=?
               ORDER BY available_at, workspace, event_id LIMIT 1""",
            (now,),
        ).fetchone()
        if row is None:
            return None
        db.execute(
            """UPDATE outbox SET attempt=attempt+1, available_at=?
               WHERE workspace=? AND event_id=?""",
            (now + lease, row[0], row[1]),
        )
        return Claim(Request(*row[:3]), row[3] + 1)


def deliver(crm: Path, job: Claim) -> bool:
    """Return True on creation or False if this exact write already succeeded."""
    with transaction(crm) as db:
        inserted = db.execute(
            """INSERT INTO tickets VALUES (?, ?, ?)
               ON CONFLICT (workspace, event_id) DO NOTHING""",
            job.request.fields,
        ).rowcount
        if not inserted:
            saved = db.execute(
                "SELECT title FROM tickets WHERE workspace=? AND event_id=?",
                job.request.fields[:2],
            ).fetchone()
            if saved[0] != job.request.title:
                raise ValueError("the CRM has conflicting data for this event")
        return bool(inserted)


def acknowledge(source: Path, job: Claim) -> bool:
    """A superseded worker cannot acknowledge a newer claim."""
    with transaction(source) as db:
        return bool(db.execute(
            """UPDATE outbox SET delivered=1
               WHERE workspace=? AND event_id=? AND attempt=? AND delivered=0""",
            (*job.request.fields[:2], job.attempt),
        ).rowcount)


if __name__ == "__main__":
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as folder:
        source, crm = Path(folder) / "source.db", Path(folder) / "crm.db"
        initialize(source, crm)
        submit(source, Request("demo", "evt-17", "Schedule an onboarding call"))
        first = claim(source, now=0)
        print("First write created a ticket:", deliver(crm, first))
        print("Simulated crash before acknowledgement")
        retry = claim(source, now=30)
        print("Retry created another ticket:", deliver(crm, retry))
        print("Late acknowledgement accepted:", acknowledge(source, first))
        print("Current acknowledgement accepted:", acknowledge(source, retry))
        with transaction(crm) as db:
            print("Tickets in CRM:", db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0])
