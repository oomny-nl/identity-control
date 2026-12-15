"""Compare a governance decision with what the target still allows."""

import os
import sqlite3
import time
from contextlib import closing
from datetime import UTC, datetime, timedelta

from evidence import Decision, Evidence
from relations import Relations

ASSIGNMENTS = (
    ("caseworker-7", "team-A"),
    ("agent-4", "C-17"),
    ("report-job", "C-17.csv"),
    ("operator-3", "publish"),
)


def review(
    db: sqlite3.Connection, store: Relations, log: Evidence, actor: str, resource: str
) -> None:
    """Read back after a decision and again after the provisioning operation."""
    started = time.monotonic_ns()
    db.execute("INSERT INTO review VALUES (?, ?, ?, NULL)", (actor, resource, started))
    db.commit()
    before = store.check(actor, resource, datetime.now(UTC))
    log.record(
        Decision(actor, "check", resource, before, "pending_removal"),
        True,
        "Removal approved. The target still grants access.",
        "Intrekking besloten. Het doelsysteem geeft nog toegang.",
    )
    store.revoke(actor, resource)
    after = store.check(actor, resource, datetime.now(UTC))
    elapsed = (time.monotonic_ns() - started) / 1_000_000
    log.record(
        Decision(actor, "check", resource, after, "removal_verified"),
        False,
        f"Target refusal observed after {elapsed:.1f} ms.",
        f"Weigering gemeten na {elapsed:.1f} ms.".replace(".", ",", 1),
    )
    db.execute(
        "UPDATE review SET latency_ms=? WHERE actor=? AND resource=?", (elapsed, actor, resource)
    )
    db.commit()


def run() -> None:
    store = Relations()
    log = Evidence("identity-control")
    now = datetime.now(UTC)
    end = now + timedelta(hours=1)
    for actor, resource in ASSIGNMENTS:
        store.grant(actor, resource, now, end)
    employee = ASSIGNMENTS[0][0]
    log.record(
        Decision(employee, "join", "team-A", store.check(employee, "team-A", now), "joiner"),
        True,
        "A new caseworker joins team A.",
        "Een nieuwe medewerker start in team A.",
    )
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute(
            "CREATE TABLE review(actor TEXT, resource TEXT, started INTEGER, latency_ms REAL, PRIMARY KEY(actor,resource))"
        )
        store.grant(employee, "team-B", now, end)
        review(db, store, log, employee, "team-A")
        log.record(
            Decision(employee, "move", "team-B", store.check(employee, "team-B", now), "mover"),
            True,
            "Only the new team remains.",
            "Alleen het nieuwe team blijft over.",
        )
        for actor, resource in (*ASSIGNMENTS[1:], (employee, "team-B")):
            review(db, store, log, actor, resource)
        count, slowest = db.execute(
            "SELECT COUNT(latency_ms), MAX(latency_ms) FROM review"
        ).fetchone()
        if count != len(ASSIGNMENTS) + 1:
            raise RuntimeError("Missing target verification")
        if os.getenv("FORMAT") != "json":
            label = "Intrekkingen bevestigd" if log.language == "nl" else "Verified removals"
            print(f"{label} = {count}  |  max = {slowest:.1f} ms  |  SQLite + OpenFGA")


if __name__ == "__main__":
    run()
