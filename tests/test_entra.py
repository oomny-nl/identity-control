from uuid import uuid4

import pytest

import entra


class Directory:
    def __init__(self, fail_at):
        self.tenant, self.member, self.team = uuid4(), uuid4(), uuid4()
        self.groups = []
        self.members = []
        self.fail_at = fail_at

    def create(self, body):
        assert body["mailEnabled"] is False and body["securityEnabled"] is True
        if self.groups and self.fail_at == "second":
            raise RuntimeError("Cannot create second group")
        self.groups.append(self.team if self.groups else self.member)
        return {**body, "id": str(self.groups[-1])}

    def delete(self, path):
        if path == f"/groups/{self.team}/members/{self.member}/$ref":
            if self.fail_at != "stale":
                self.members.clear()
            return
        assert path == f"/groups/{self.groups[-1]}"
        if self.fail_at != "cleanup" or len(self.groups) > 1:
            self.groups.pop()

    def request(self, method, path, body=None):
        if method == "GET":
            if path.startswith("/organization?"):
                return {"value": [{"id": str(self.tenant)}]}
            if path.startswith("/groups?"):
                return {"value": [{"id": str(item)} for item in self.groups]}
            assert path == f"/groups/{self.team}/members?$select=id"
            return {"value": [{"id": str(item)} for item in self.members]}
        if method == "DELETE":
            self.delete(path)
            return {}
        assert method == "POST"
        if path == "/groups":
            return self.create(body)
        assert path == f"/groups/{self.team}/members/$ref"
        assert body == {"@odata.id": f"{entra.GRAPH}/groups/{self.member}"}
        if self.fail_at == "member":
            raise RuntimeError("Cannot add member")
        self.members.append(self.member)
        return {}


@pytest.mark.parametrize("fail_at", ["none", "tenant", "second", "member", "stale", "cleanup"])
def test_lab(monkeypatch, fail_at):
    lab = Directory(fail_at)
    tenant, team, member = lab.tenant, lab.team, lab.member
    monkeypatch.setattr(entra, "request", lab.request)
    if fail_at == "stale":
        now = iter(range(0, 1000000, 70))
        monkeypatch.setattr(entra.time, "monotonic", lambda: next(now))
    if fail_at == "none":
        result = entra.run(tenant)
        assert result["lab_groups_removed"] is True
        assert result["after_local_decision"] is True
        assert result["after_removal"] is False
        assert result["decision_to_readback_ms"] >= 0
        assert all(str(item) not in str(result) for item in (team, member, tenant))
    else:
        with pytest.raises(RuntimeError):
            entra.run(uuid4() if fail_at == "tenant" else tenant)
    assert lab.groups == ([member] if fail_at == "cleanup" else [])


@pytest.mark.parametrize("page", [{}, {"value": None}, {"value": [], "@odata.nextLink": "more"}])
def test_incomplete_is_not_empty(monkeypatch, page):
    monkeypatch.setattr(entra, "request", lambda method, path: page)
    with pytest.raises(ValueError):
        entra.ids("/groups")
