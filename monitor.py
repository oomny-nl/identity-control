"""Verify the synthetic OpenFGA decisions through Grafana's data source proxy."""

import base64
import io
import json
import os
from contextlib import redirect_stdout
from datetime import UTC, datetime
from http.client import HTTPConnection

from demo import ASSIGNMENTS, run


def request(service: str, method: str, path: str, body: dict) -> dict:
    """Send only to the two isolated services. Never forward Grafana credentials."""
    host, port = {"search": ("search", 9200), "grafana": ("grafana", 3000)}[service]
    headers = {"Content-Type": "application/json"}
    if service == "grafana":
        secret = ("admin:" + os.environ["GRAFANA_PASS"]).encode()
        headers["Authorization"] = "Basic " + base64.b64encode(secret).decode()
    conn = HTTPConnection(host, port, timeout=30)
    try:
        conn.request(method, path, json.dumps(body), headers)
        response = conn.getresponse()
        if response.status not in (200, 201):
            raise RuntimeError(f"{service} {path}: HTTP {response.status}")
        return json.loads(response.read())
    finally:
        conn.close()


def collect() -> list[dict]:
    """Run the same governance operations as make demo, retaining their trace."""
    output = io.StringIO()
    with redirect_stdout(output):
        run()
    return [json.loads(line) for line in output.getvalue().splitlines()]


def verify(records: list[dict], response: dict) -> None:
    """Require one complete trace and a matching refusal for every pending removal."""
    hits = response["hits"]
    if hits["total"] != {"value": 12, "relation": "eq"} or len(records) != 12:
        raise ValueError("Expected exactly 12 decisions")
    if response["timed_out"] is not False or response["_shards"]["failed"] != 0:
        raise RuntimeError("Incomplete search response")
    observed = [hit["_source"] for hit in hits["hits"]]
    if json.dumps(observed, sort_keys=True) != json.dumps(records, sort_keys=True):
        raise ValueError("Grafana returned different decisions")
    if len({row["trace"] for row in records}) != 1:
        raise ValueError("Mixed traces")
    verify_pairs(records)


def verify_pairs(records: list[dict]) -> None:
    """Check that the refusal belongs to the same permission as the stale grant."""
    expected = (*ASSIGNMENTS, (ASSIGNMENTS[0][0], "team-B"))
    for (actor, resource), index in zip(expected, (1, 4, 6, 8, 10), strict=True):
        pair = records[index : index + 2]
        for row, rule, allowed in zip(pair, ("pending_removal", "removal_verified"), (True, False)):
            if (row["actor"], row["resource"], row["rule"]) != (actor, resource, rule):
                raise ValueError("Unmatched revocation")
            if row["allowed"] is not allowed:
                raise ValueError("Unexpected target response")


def monitor() -> None:
    """Index the trace and query it via the provisioned OpenSearch data source."""
    rows = collect()
    for row in rows:
        row["indexedAt"] = datetime.now(UTC).isoformat(timespec="milliseconds")
        request("search", "PUT", f"/decisions/_create/{row['step']}", row)
    request("search", "POST", "/decisions/_refresh", {})
    source = {
        "name": "Decisions",
        "uid": "decisions",
        "type": "grafana-opensearch-datasource",
        "url": "http://search:9200",
        "access": "proxy",
        "jsonData": {
            "database": "decisions",
            "flavor": "opensearch",
            "version": "2.19.9",
            "timeField": "indexedAt",
        },
    }
    request("grafana", "POST", "/api/datasources", source)
    query = {
        "query": {"term": {"trace.keyword": rows[0]["trace"]}},
        "sort": [{"step": "asc"}],
        "size": 12,
    }
    path = "/api/datasources/proxy/uid/decisions/decisions/_search"
    verify(rows, request("grafana", "POST", path, query))
    if os.getenv("LANGUAGE") == "nl":
        print("Grafana · 12 beslissingen · 5 intrekkingen bevestigd")
    else:
        print("Grafana · 12 decisions · 5 removals verified")


if __name__ == "__main__":
    monitor()
