![Lindevoort · Toegangscontrole](assets/cover.nl.svg)

# Werkt een ingetrokken recht nog?

[English](README.md) · [Alle demo’s](https://github.com/oomny-nl/.github/blob/main/profile/README.nl.md)

Bij een overstap blijft een oud recht bestaan. Vergelijk het besluit met de reactie van het doelsysteem en controleer bij vertrek alle gekoppelde intrekkingen.

[Bekijk de samenvatting · 64 s](walkthroughs/identity-control.nl.mp4) · [Lees de stappen](walkthroughs/identity-control.nl.md)

[![De stappen van de lokale proef · identity-control](walkthrough.nl.gif)](walkthroughs/identity-control.nl.mp4)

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

Alle 30 lokale tests slaagden. De standaarddemo gaf de volgende uitkomsten.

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

## Kan monitoring elke intrekking bevestigen?

Voer `make monitor LANGUAGE=nl` uit met Docker Compose en OpenSSL op amd64 of
arm64. De client schrijft de 12 beslissingen van een nieuwe uitvoering naar
OpenSearch 2.19.9. Via de gegevensbronproxy van Grafana 13.4.0 en de
OpenSearch-plug-in 2.34.9 leest hij de gebeurtenissen terug op correlatie-ID.
Voor elk van de vijf besloten intrekkingen moet een latere weigering voor
dezelfde identiteit en bevoegdheid zichtbaar zijn. Onvolledige, extra en
afwijkende resultaten keurt de proef af. De tijden geven de indexering na afloop aan.

De proef controleert de API. Meldingen en de vertraging van een dashboard
vallen erbuiten. Het tijdelijke netwerk heeft geen gepubliceerde poorten.
OpenSearch draait zonder beveiligingsplug-in voor uitsluitend fictieve gegevens.
De build controleert de SHA-256 van het plug-inarchief per platform.
Na de proef verdwijnt de tijdelijke omgeving.

## Wat vond Microsoft Sentinel?

Op 17 december 2026 gaf een tijdelijke Sentinel-werkruimte alle twaalf beslissingen
uit één lokale OpenFGA-proef terug. De [KQL-query](evidence/sentinel.kql) vond vijf
intrekkingen bij vier identiteiten. De rapporttaak kon C-17 bijvoorbeeld in stap 7
nog lezen. In stap 8 weigerde het doelsysteem hetzelfde verzoek.

De eerste import maakte de watchlist aan maar gaf geen rijen terug. We hebben de
regels afzonderlijk ingevoerd. De beheer-API, de tabel Watchlist en `_GetWatchlist`
gaven voor alle twaalf regels dezelfde zes velden terug als de bron.
Importeer [het CSV-bestand](evidence/sentinel.csv) in een testwerkruimte als
watchlist `iamlabexample` met zoeksleutel `TraceRef`. De naam en het correlatie-ID
zijn vervangen door voorbeeldwaarden. Wacht tot alle twaalf regels zichtbaar zijn.
De proef toont het verband tussen geïmporteerde beslissingen. Livekoppelingen en
alarmering zijn nog niet getest.

## Welke intrekkingen bevestigde Power BI?

Open het [Power BI-project](powerbi/Lindevoort.pbip) vanuit een lokale kopie in
Power BI Desktop met ondersteuning voor PBIP en PBIR. Vernieuw het model en kies
een identiteit in de staafgrafiek om de gebeurtenissen te bekijken. De Nederlandse
en Engelse pagina gebruiken dezelfde [ingesloten gegevens](powerbi/Lindevoort.SemanticModel/model.bim)
als de Sentinel-proef. Een liveverbinding is niet nodig.

Op 17 december 2026 gaf [DAX](powerbi/checks.dax) in Power BI Service 12 gebeurtenissen,
4 identiteiten en 5 bevestigde intrekkingen terug. Een intrekking telt alleen mee
als de vorige stap voor dezelfde opdracht, identiteit en hetzelfde doel nog toegang
gaf in afwachting van de intrekking. De medewerker had twee intrekkingen. De agent,
de rapporttaak en de beheerder hadden er elk één.

De dienst gaf alle 72 bronwaarden, beide pagina’s en de verwachte veldkoppelingen
van de tien visuals terug. Het tijdelijke rapport en model zijn verwijderd uit de
persoonlijke werkruimte. De proef betrof de API’s. Weergave in Desktop, delen en
liveverversing vanuit Sentinel zijn nog niet getest.

## Nog niet gevalideerd

SailPoint Identity Security Cloud is niet getest. midPoint is het enige product voor
identity governance in deze proef. Entra PIM zit ook niet in de controleronde.

IAM 2027 · Trends 2, 3, 4, 6, 7 · [Apache-2.0](LICENSE)
