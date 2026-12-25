# Does a revoked right still work?

[Back to the lab](../README.md) · [Recording · 64 s](identity-control.en.mp4)

Local run · synthetic data

| Step | Event | Result | Detail |
| --- | --- | --- | --- |
| 1 | A new caseworker joins team A. | ALLOW | `caseworker-7 / join / team-A / joiner` |
| 2 | Removal approved. The target still grants access. | ALLOW | `caseworker-7 / check / team-A / pending_removal` |
| 3 | Target refusal observed after 2.0 ms. | DENY | `caseworker-7 / check / team-A / removal_verified` |
| 4 | Only the new team remains. | ALLOW | `caseworker-7 / move / team-B / mover` |
| 5 | Removal approved. The target still grants access. | ALLOW | `agent-4 / check / C-17 / pending_removal` |
| 6 | Target refusal observed after 1.6 ms. | DENY | `agent-4 / check / C-17 / removal_verified` |
| 7 | Removal approved. The target still grants access. | ALLOW | `report-job / check / C-17.csv / pending_removal` |
| 8 | Target refusal observed after 1.5 ms. | DENY | `report-job / check / C-17.csv / removal_verified` |
| 9 | Removal approved. The target still grants access. | ALLOW | `operator-3 / check / publish / pending_removal` |
| 10 | Target refusal observed after 1.5 ms. | DENY | `operator-3 / check / publish / removal_verified` |
| 11 | Removal approved. The target still grants access. | ALLOW | `caseworker-7 / check / team-B / pending_removal` |
| 12 | Target refusal observed after 1.6 ms. | DENY | `caseworker-7 / check / team-B / removal_verified` |
