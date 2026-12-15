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

The local run passed 7 tests and produced these decisions.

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

## Untested integrations

SailPoint ISC, midPoint, Sentinel, Grafana, OpenSearch, Power BI, Entra PIM.

IAM 2027 · Trends 2, 3, 4, 6, 7 · [Apache-2.0](LICENSE)
