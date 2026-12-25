![Lindevoort · Access reviews](assets/cover.en.svg)

# Does a revoked right still work?

[Nederlands](README.nl.md) · [All demos](https://github.com/oomny-nl)

A team transfer leaves an old entitlement in place. Compare the review decision with the target response, then verify every linked removal when the employee leaves.

[Watch the summary · 64 s](walkthroughs/identity-control.en.mp4) · [Read the transcript](walkthroughs/identity-control.en.md)

[![Local outcomes in order · identity-control](walkthrough.en.gif)](walkthroughs/identity-control.en.mp4)

## Run the case

```sh
make demo
make test
make down
```

Requires Docker Compose and Make. The first build downloads images and packages. Every case uses synthetic data.

## Architecture and limits

```mermaid
flowchart LR
    A["Staff change"] --> B["SQLite review"] --> C["OpenFGA"] --> D["read-back"]
```

Five measured local intervals include committing the decision, reading back, removing the tuple and checking again. The staffing event and inventory are synthetic. These measurements describe this run only.

## Local test results

The local run passed 30 tests. The standard demo produced these decisions.

```text
01  ALLOW  A new caseworker joins team A.
02  ALLOW  Removal approved. The target still grants access.
03  DENY   Target refusal observed after 2.0 ms.
04  ALLOW  Only the new team remains.
05  ALLOW  Removal approved. The target still grants access.
06  DENY   Target refusal observed after 1.6 ms.
07  ALLOW  Removal approved. The target still grants access.
08  DENY   Target refusal observed after 1.5 ms.
09  ALLOW  Removal approved. The target still grants access.
10  DENY   Target refusal observed after 1.5 ms.
11  ALLOW  Removal approved. The target still grants access.
12  DENY   Target refusal observed after 1.6 ms.
```

Use `FORMAT=json make demo` for one JSON record per step. Unexpected outcomes stop the demo. `make down` removes the disposable lab.

## Microsoft Entra ID · tested separately

[One live run](evidence/entra-membership.json) on 15 December 2026 used Azure CLI 2.94.1
and Microsoft Graph v1.0. Two empty groups represented a team and a synthetic case.
The membership was still visible after the local SQLite decision. After the removal
request, Graph reported an empty membership list. The interval from decision to read-back
was 1,256.9 ms, including local and CLI overhead. Both test groups were removed.

To reproduce, sign in with Azure CLI in a dedicated lab directory that allows group
management. Check the directory against your lab records. Set `LAB_TENANT_ID` to that UUID.
Use Python 3.11 or later.

```sh
python3 entra.py --lab-tenant "$LAB_TENANT_ID"
```

The optional script creates and deletes two temporary security groups without assigning
roles or application access. It checks direct membership only. A timeout can leave test
objects behind. Inspect groups starting with `iam2027-` in the lab before retrying.
This run did not measure application access, session revocation or PIM.

## When does the old team lose access?

Run `make midpoint` with Docker Compose and OpenSSL. The test creates a private
midPoint 4.10.5 instance with PostgreSQL 16. After the transfer to B, midPoint
reports only B in both the assignment and the computed membership. OpenFGA
still allows A. The Python client then removes A, grants B and checks both
decisions again. The timer starts after the midPoint read-back and covers
the client and target operations. It measures this test client, not a native
provisioning connector. The temporary project and its volumes are removed on exit.

## Can monitoring confirm each removal?

Run `make monitor` with Docker Compose and OpenSSL on amd64 or arm64. The
client writes the 12 decisions from a fresh run to OpenSearch 2.19.9. It queries
that trace through the Grafana 13.4.0 data source proxy with the OpenSearch
plug-in 2.34.9. Each of five pending removals must have a subsequent denial
for the same identity and resource. Partial results, extra hits and mismatched
records fail the check. The timestamps mark indexing after the demo.

This checks the API path. It does not measure dashboard latency or alerts.
The disposable network has no published ports. OpenSearch runs without its
security plug-in for synthetic data only. The build checks the plug-in archive
against its platform-specific SHA-256 digest. The test removes its stack on exit.

## What did Microsoft Sentinel find?

On 17 December 2026, a temporary Sentinel workspace returned all 12 decisions
from one local OpenFGA run. The [KQL query](evidence/sentinel.kql) found five
removals across four identities. For example, the reporting job could still
read C-17 at step 7. The target denied the same request at step 8.

The initial bulk upload created the watchlist but returned no rows. We wrote
each item separately and compared the management API, the Watchlist table
and `_GetWatchlist` with the original trace. All six fields matched on every row.
To repeat the query in a test workspace, import [the CSV](evidence/sentinel.csv)
as a watchlist named `iamlabexample` with `TraceRef` as the search key.
The alias and trace ID are placeholders. Wait for 12 rows before comparing.
This tests correlation of imported data. Live connectors and alerts remain untested.

## Which removals did Power BI confirm?

Open the [Power BI project](powerbi/Lindevoort.pbip) from a local checkout in
Power BI Desktop with PBIP and PBIR support. Refresh the model and select an identity
in the bar chart to inspect its events. The English and Dutch pages use the same
[embedded rows](powerbi/Lindevoort.SemanticModel/model.bim) from the Sentinel sample.
No live data source is required.

On 17 December 2026, [DAX](powerbi/checks.dax) in Power BI Service returned 12 events,
4 identities and 5 verified removals. A removal counts only when the previous step
still allowed access pending removal for the same trace, actor and target.
The caseworker had two removals. The agent, reporting job and operator had one each.

The service returned all 72 source values, both pages and the expected field bindings
for all ten visuals. We deleted the temporary report and model from the personal
workspace. The check covered the service APIs. Desktop rendering, sharing and live
refresh from Sentinel remain untested.

## Untested integrations

SailPoint Identity Security Cloud was not tested. midPoint is the only identity
governance product in this lab. Entra PIM is not part of the review workflow either.

IAM 2027 · Trends 2, 3, 4, 6, 7 · [Apache-2.0](LICENSE)
