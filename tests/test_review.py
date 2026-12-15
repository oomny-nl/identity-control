import sqlite3
from contextlib import closing

import pytest

from demo import review, run
from evidence import Evidence
from relations import Relations


def test_scenario():
    run()


def test_already_absent_is_not_counted_as_a_measured_removal():
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE review(actor,resource,started,latency_ms)")
        with pytest.raises(RuntimeError, match="Unexpected decision"):
            review(db, Relations(), Evidence("test"), "a", "case")
        assert db.execute("SELECT COUNT(latency_ms) FROM review").fetchone() == (0,)
