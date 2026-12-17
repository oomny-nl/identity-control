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

Alle 22 lokale tests slaagden. De standaarddemo gaf de volgende uitkomsten.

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

## Microsoft Entra ID · afzonderlijk getest

[Een echte meting](evidence/entra-membership.json) op 15 december 2026 gebruikte
Azure CLI 2.94.1 en Microsoft Graph v1.0. Twee lege groepen stelden een team en een
fictief dossier voor. Het lidmaatschap was na het lokale SQLite-besluit nog zichtbaar.
Na de verwijderopdracht gaf Graph een lege ledenlijst terug. Tussen het besluit en die
controle verstreken 1.256,9 ms, inclusief de lokale verwerking en de CLI-aanroepen.
Beide testgroepen zijn verwijderd.

Meld je voor deze proef met Azure CLI aan in een aparte labtenant met rechten voor
groepsbeheer. Controleer het tenant-ID aan de hand van je labgegevens. Zet `LAB_TENANT_ID` op die UUID.
Gebruik Python 3.11 of hoger.

```sh
python3 entra.py --lab-tenant "$LAB_TENANT_ID"
```

Het optionele script maakt twee tijdelijke beveiligingsgroepen zonder rollen of
applicatietoegang en verwijdert ze weer. Het meet direct groepslidmaatschap. Controleer
na een time-out de groepen met voorvoegsel `iam2027-` in de labtenant. Applicatietoegang,
sessie-intrekking en PIM vallen buiten deze meting.

## Wanneer vervalt de toegang tot het oude team?

Voer `make midpoint LANGUAGE=nl` uit met Docker Compose en OpenSSL. De proef
start een afgeschermde omgeving met midPoint 4.10.5 en PostgreSQL 16. Na de
overstap naar B ziet midPoint alleen B in de toewijzing en in het berekende
lidmaatschap. OpenFGA geeft nog toegang tot A. De Python-client trekt A in,
kent B toe en controleert beide beslissingen opnieuw. De meting begint na
de controle in midPoint en omvat het werk van de client en OpenFGA. De
proef gebruikt geen ingebouwde provisioningconnector. Bij afsluiten verdwijnen
het tijdelijke project en de volumes.

## Nog niet gevalideerd

SailPoint ISC, Sentinel, Grafana, OpenSearch, Power BI, Entra PIM.

IAM 2027 · Trends 2, 3, 4, 6, 7 · [Apache-2.0](LICENSE)
