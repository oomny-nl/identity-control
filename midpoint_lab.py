"""Read back computed midPoint roles and compare them with OpenFGA decisions."""

import base64
import json
import os
import time
import uuid
from datetime import UTC, datetime, timedelta
from http.client import HTTPConnection, RemoteDisconnected

from relations import Relations


def api(path: str, data: dict | None = None) -> tuple[int, bytes]:
    """Communicate only with the disposable server on the private Compose network."""
    credentials = base64.b64encode(("administrator:" + os.environ["MP_PASS"]).encode()).decode()
    headers = {
        "Authorization": "Basic " + credentials,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    client = HTTPConnection("midpoint", 8080, timeout=60)
    try:
        body = json.dumps(data) if data else None
        client.request("PUT" if data else "GET", "/midpoint/ws/rest/" + path, body, headers)
        result = client.getresponse()
        return result.status, result.read()
    finally:
        client.close()


def wait_ready() -> None:
    """Wait for the authenticated API rather than a listening TCP socket."""
    for _ in range(120):
        try:
            status, _ = api("self")
        except (ConnectionRefusedError, RemoteDisconnected):
            status = 503
        if status == 200:
            return
        if status not in (404, 502, 503):
            raise RuntimeError(f"midPoint readiness failed with HTTP {status}")
        time.sleep(2)
    raise TimeoutError("Timed out waiting for midPoint")


def put(kind: str, oid: str, name: str, **fields: object) -> None:
    """Write a synthetic lab object to a newly generated identifier."""
    obj = {"oid": oid, "name": name, **fields}
    status, _ = api(f"{kind}s/{oid}", {kind: obj})
    if status not in (200, 201, 204):
        raise RuntimeError(f"midPoint {kind} update failed with HTTP {status}")


def verify_membership(user: str, role: str) -> None:
    """Require the computed role and its direct assignment to agree."""
    status, payload = api("users/" + user)
    if status != 200:
        raise RuntimeError(f"midPoint membership lookup failed with HTTP {status}")
    obj = json.loads(payload)["user"]
    if obj["oid"] != user:
        raise ValueError("Unexpected identity")
    for key in ("assignment", "roleMembershipRef"):
        entries = obj[key]
        if isinstance(entries, dict):
            entries = [entries]
        if not isinstance(entries, list) or len(entries) != 1:
            raise ValueError(f"Unexpected number of {key} values")
        ref = entries[0]["targetRef"] if key == "assignment" else entries[0]
        if ref["oid"] != role:
            raise ValueError(f"Unexpected {key}")


def run() -> None:
    """Measure three states without assuming that midPoint provisions OpenFGA."""
    wait_ready()
    dutch = os.getenv("LANGUAGE") == "nl"
    actor = "caseworker-7"
    user, old, new = (str(uuid.uuid4()) for _ in range(3))
    put("role", old, "team-A")
    put("role", new, "team-B")
    store = Relations()

    def assign(role: str, team: str) -> None:
        put("user", user, actor, assignment=[{"targetRef": {"oid": role, "type": "RoleType"}}])
        verify_membership(user, role)
        print(f"midPoint: {actor} · {team}", flush=True)

    assign(old, "team-A")
    now = datetime.now(UTC)
    store.grant(actor, "team-A", now, now + timedelta(hours=1))
    assign(new, "team-B")
    start = time.monotonic_ns()
    now = datetime.now(UTC)
    if not store.check(actor, "team-A", now) or store.check(actor, "team-B", now):
        raise RuntimeError("Unexpected pre-provisioning access")
    print("OpenFGA geeft nog toegang tot A" if dutch else "OpenFGA still allows A")
    store.revoke(actor, "team-A")
    store.grant(actor, "team-B", now, now + timedelta(hours=1))
    current = datetime.now(UTC)
    if store.check(actor, "team-A", current) or not store.check(actor, "team-B", current):
        raise RuntimeError("Provisioning did not converge")
    elapsed = (time.monotonic_ns() - start) / 1e6
    label = "A geweigerd, B toegestaan" if dutch else "A denied, B allowed"
    print(f"OpenFGA: {label} · {elapsed:.1f} ms")


if __name__ == "__main__":
    run()
