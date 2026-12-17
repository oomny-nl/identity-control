import json

import pytest

import midpoint_lab


@pytest.mark.parametrize(
    "user,role,computed",
    [
        ("someone-else", "B", ["B"]),
        ("worker", "A", ["B"]),
        ("worker", "B", ["A"]),
        ("worker", "B", ["A", "B"]),
        ("worker", "B", []),
    ],
)
def test_wrong_or_stale_membership(monkeypatch, user, role, computed):
    record = {
        "oid": user,
        "assignment": {"targetRef": {"oid": role}},
        "roleMembershipRef": [{"oid": item} for item in computed],
    }
    monkeypatch.setattr(midpoint_lab, "api", lambda _: (200, json.dumps({"user": record})))
    with pytest.raises(ValueError):
        midpoint_lab.verify_membership("worker", "B")


def test_fail_on_authentication_error(monkeypatch):
    monkeypatch.setattr(midpoint_lab, "api", lambda _: (401, b""))
    with pytest.raises(RuntimeError, match="401"):
        midpoint_lab.wait_ready()
