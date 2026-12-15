![Lindevoort · Toegangscontrole](assets/cover.nl.svg)

# Werkt een ingetrokken recht nog?

[English](README.md) · [Alle demo’s](https://github.com/oomny-nl/identity-2027/blob/main/README.nl.md)

Bij een overstap blijft een oud recht bestaan. Vergelijk het besluit met de reactie van het doelsysteem en controleer bij vertrek alle gekoppelde intrekkingen.

[Bekijk de samenvatting · 64 s](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-control.nl.mp4) · [Lees de stappen](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-control.nl.json)

![De stappen van de lokale proef · identity-control](walkthrough.nl.gif)

## Zelf uitvoeren

```sh
make demo LANGUAGE=nl
make test
make down
```

Vereist Docker Compose en Make. De eerste build downloadt images en pakketten. Alle scenario’s gebruiken fictieve gegevens.

## Architectuur en grenzen

```mermaid
flowchart LR
    A["Personeelswijziging"] --> B["SQLite-besluit"] --> C["OpenFGA"] --> D["nacontrole"]
```

De vijf lokale intervallen omvatten het opslaan van het besluit, uitlezen, intrekken en opnieuw controleren. De personeelswijziging en inventaris zijn fictief. Deze metingen gelden alleen voor deze run.

## Lokale testresultaten

De lokale run leverde 7 geslaagde tests en de volgende uitkomsten op.

```text
01  JA     Een nieuwe medewerker start in team A.
02  JA     Intrekking besloten. Het doelsysteem geeft nog toegang.
03  NEE    Weigering gemeten na 1,7 ms.
04  JA     Alleen het nieuwe team blijft over.
05  JA     Intrekking besloten. Het doelsysteem geeft nog toegang.
06  NEE    Weigering gemeten na 1,6 ms.
07  JA     Intrekking besloten. Het doelsysteem geeft nog toegang.
08  NEE    Weigering gemeten na 1,6 ms.
09  JA     Intrekking besloten. Het doelsysteem geeft nog toegang.
10  NEE    Weigering gemeten na 1,6 ms.
11  JA     Intrekking besloten. Het doelsysteem geeft nog toegang.
12  NEE    Weigering gemeten na 2,0 ms.
```

Met `FORMAT=json make demo` krijg je één JSON-regel per stap. Een onverwachte uitkomst stopt de demo. `make down` verwijdert de lokale demo-omgeving.

## Nog niet gevalideerd

SailPoint ISC, midPoint, Sentinel, Grafana, OpenSearch, Power BI, Entra PIM.

IAM 2027 · Trends 2, 3, 4, 6, 7 · [Apache-2.0](LICENSE)
