from copy import deepcopy

import pytest

from monitor import collect, verify


@pytest.fixture
def observed(monkeypatch):
    monkeypatch.setenv("FORMAT", "json")
    rows = collect()
    return rows, {
        "timed_out": False,
        "_shards": {"failed": 0},
        "hits": {
            "total": {"value": len(rows), "relation": "eq"},
            "hits": [{"_source": deepcopy(row)} for row in rows],
        },
    }


def test_complete_trace(observed):
    verify(*observed)


def test_refuse_partial_results(observed):
    rows, answer = observed
    answer["_shards"]["failed"] = 1
    with pytest.raises(RuntimeError, match="Incomplete"):
        verify(rows, answer)


def test_refuse_duplicate(observed):
    rows, answer = observed
    answer["hits"]["total"]["value"] += 1
    with pytest.raises(ValueError, match="12 decisions"):
        verify(rows, answer)


def test_refuse_untyped_decision(observed):
    rows, answer = observed
    answer["hits"]["hits"][2]["_source"]["allowed"] = 0
    with pytest.raises(ValueError, match="different decisions"):
        verify(rows, answer)


@pytest.mark.parametrize(
    "key,value",
    [
        ("actor", "other"),
        ("resource", "other"),
        ("allowed", True),
        ("trace", "other"),
    ],
)
def test_refuse_inconsistent_pair_even_if_index_matches(observed, key, value):
    rows, answer = observed
    rows[2][key] = value
    answer["hits"]["hits"][2]["_source"][key] = value
    with pytest.raises(ValueError):
        verify(rows, answer)
