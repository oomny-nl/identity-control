![Lindevoort · Access reviews](assets/cover.en.svg)

# Does a revoked right still work?

[Nederlands](README.nl.md) · [All demos](https://github.com/oomny-nl/identity-2027)

A team transfer leaves an old entitlement in place. Compare the review decision with the target response, then verify every linked removal when the employee leaves.

[Watch the summary · 64 s](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-control.en.mp4) · [Read the transcript](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-control.en.json)

![Local outcomes in order · identity-control](walkthrough.en.gif)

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

The local run passed 22 tests. The standard demo produced these decisions.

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

## Untested integrations

SailPoint ISC, Sentinel, Grafana, OpenSearch, Power BI, Entra PIM.

IAM 2027 · Trends 2, 3, 4, 6, 7 · [Apache-2.0](LICENSE)
