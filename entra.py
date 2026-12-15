"""Run a direct membership review in a dedicated Microsoft Entra test directory."""

import argparse
import json
import sqlite3
import subprocess
import time
from contextlib import ExitStack, closing
from datetime import UTC, datetime
from urllib.parse import quote, urlencode
from uuid import UUID, uuid4

GRAPH = "https://graph.microsoft.com/v1.0"


def request(method: str, path: str, body: dict | None = None) -> dict:
    """Use the active Azure CLI login without logging directory data."""
    args = ["az", "rest", "--method", method, "--url", GRAPH + path, "--output", "json"]
    if body is not None:
        args += ["--headers", "Content-Type=application/json", "--body", json.dumps(body)]
    result = subprocess.run(args, capture_output=True, timeout=60, check=False)
    if result.returncode:
        raise RuntimeError(f"Graph {method} failed. Check lab login, permissions and cleanup.")
    if not result.stdout.strip() and method != "GET":
        return {}
    data = json.loads(result.stdout)
    if not isinstance(data, dict):
        raise TypeError("Unexpected Graph reply. Verify the lab objects manually.")
    return data


def ids(path: str) -> list[UUID]:
    """Accept only a complete page of directory IDs, including an explicit empty list."""
    page = request("GET", path)
    rows = page.get("value")
    if "@odata.nextLink" in page or not isinstance(rows, list):
        raise ValueError("Incomplete Graph collection. Check the lab before retrying.")
    return [UUID(item["id"]) for item in rows]


def create_group(name: str, cleanup: ExitStack) -> UUID:
    """Register cleanup only for the exact ID returned by this creation request."""
    data = request(
        "POST",
        "/groups",
        {
            "displayName": name,
            "mailNickname": name,
            "mailEnabled": False,
            "securityEnabled": True,
            "groupTypes": [],
        },
    )
    if data.get("displayName") != name or data.get("mailEnabled") is not False:
        raise ValueError(f"Unexpected group response. Inspect {name} in the test directory.")
    group = UUID(data["id"])
    cleanup.callback(request, "DELETE", f"/groups/{group}")
    return group


def observe(path: str, expected: list[UUID], previous: list[UUID]) -> None:
    """Allow replication delay, rejecting any unrelated membership immediately."""
    limit = time.monotonic() + 60
    while True:
        actual = ids(path)
        if actual == expected:
            return
        if actual != previous or time.monotonic() >= limit:
            raise RuntimeError("Unexpected Graph membership. Inspect the lab and repeat the run.")
        time.sleep(1)


def review(team: UUID, member: UUID) -> dict:
    """Measure direct membership removal including CLI calls and Graph read-back."""
    path = f"/groups/{team}/members"
    query = path + "?$select=id"
    observe(query, [], [])
    request("POST", path + "/$ref", {"@odata.id": f"{GRAPH}/groups/{member}"})
    observe(query, [member], [])
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE review (decision TEXT)")
        start = time.monotonic_ns()
        db.execute("INSERT INTO review VALUES ('remove')")
        db.commit()
        observe(query, [member], [member])
        request("DELETE", f"{path}/{member}/$ref")
        observe(query, [], [member])
        elapsed = (time.monotonic_ns() - start) / 1_000_000
    return {
        "provider": "Microsoft Entra ID",
        "api": "Microsoft Graph v1.0",
        "check": "direct group membership",
        "observed_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "initial": False,
        "assigned": True,
        "after_local_decision": True,
        "after_removal": False,
        "decision_to_readback_ms": round(elapsed, 1),
    }


def run(tenant: UUID) -> dict:
    """Verify the selected lab tenant, exercise two empty groups and remove both."""
    if ids("/organization?$select=id") != [tenant]:
        raise RuntimeError("Wrong directory. Select the dedicated lab in Azure CLI.")
    prefix = "iam2027-" + uuid4().hex[:16]
    query = "/groups?" + urlencode(
        {"$filter": f"startswith(displayName,'{prefix}')", "$select": "id"},
        quote_via=quote,
    )
    observe(query, [], [])
    with ExitStack() as cleanup:
        member = create_group(prefix + "-case", cleanup)
        team = create_group(prefix + "-team", cleanup)
        result = review(team, member)
    if ids(query):
        raise RuntimeError(f"Cleanup not confirmed. Inspect groups named {prefix} in the lab.")
    return {**result, "lab_groups_removed": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab-tenant", type=UUID, required=True)
    print(json.dumps(run(parser.parse_args().lab_tenant), indent=2))
