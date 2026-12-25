# Werkt een ingetrokken recht nog?

[Terug naar de demo](../README.nl.md) · [Opname · 64 s](identity-control.nl.mp4)

Lokale test · fictieve gegevens

| Stap | Gebeurtenis | Uitkomst | Detail |
| --- | --- | --- | --- |
| 1 | Een nieuwe medewerker start in team A. | JA | `medewerker 7 / indiensttreding / team A` |
| 2 | Intrekking besloten. Het doelsysteem geeft nog toegang. | JA | `medewerker 7 / team A / intrekking in behandeling` |
| 3 | Weigering gemeten na 1,7 ms. | NEE | `medewerker 7 / team A / intrekking bevestigd` |
| 4 | Alleen het nieuwe team blijft over. | JA | `medewerker 7 / overplaatsing / team B` |
| 5 | Intrekking besloten. Het doelsysteem geeft nog toegang. | JA | `agent 4 / C-17 / intrekking in behandeling` |
| 6 | Weigering gemeten na 1,6 ms. | NEE | `agent 4 / C-17 / intrekking bevestigd` |
| 7 | Intrekking besloten. Het doelsysteem geeft nog toegang. | JA | `rapporttaak / C-17.csv / intrekking in behandeling` |
| 8 | Weigering gemeten na 1,6 ms. | NEE | `rapporttaak / C-17.csv / intrekking bevestigd` |
| 9 | Intrekking besloten. Het doelsysteem geeft nog toegang. | JA | `beheerder 3 / publiceren / intrekking in behandeling` |
| 10 | Weigering gemeten na 1,6 ms. | NEE | `beheerder 3 / publiceren / intrekking bevestigd` |
| 11 | Intrekking besloten. Het doelsysteem geeft nog toegang. | JA | `medewerker 7 / team B / intrekking in behandeling` |
| 12 | Weigering gemeten na 2,0 ms. | NEE | `medewerker 7 / team B / intrekking bevestigd` |
