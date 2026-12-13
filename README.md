# 3. semesterseksamen — OTARI / BisView

Eksamensprojekt på PBA i Økonomi og Informationsteknologi, 3. semester.
Case: OTARI ApS ønsker at udvikle BisView™ fra et supplement i kundespecifikke
løsninger til et selvstændigt digitalt produkt.

Projektet består af to dele:

1. **BisView-API'et:** et API, der vurderer leverandørrisiko ud fra et
   CVR-nummer: seks nøgletal fra seneste årsregnskab, en risikoscore fra 0 til 20
   med farve og et tillæg for skift i ledelsen hentet fra danskcvrapi.dk. API'et
   kører på Azure App Service og er beskyttet med en API-nøgle.
2. **HF-prototypen i Business Central:** extensionen *BisView Leverandørrisiko*
   (mappen `bc-extension/`), der viser risikoscoren direkte i Microsoft Dynamics
   365 Business Central ved at kalde API'et.

## Mappestruktur

```
3_sem_eksamen/
├── app/                    # selve API'et
│   ├── endpoints.py        # FastAPI-routes (HTTP ind/ud, validering, fejlkoder)
│   ├── service.py          # samler data, beregninger og CVR-klient pr. endpoint
│   ├── data.py             # læser CSV-filerne én gang og laver branchemedian-tabellen
│   ├── beregninger.py      # nøgletal, pointfunktioner og risikoscore
│   └── cvr_klient.py       # kald til danskcvrapi.dk (ledelsesroller) med cache
├── tests/
│   ├── test_system.py      # tester hele kæden via service
│   └── test_ledelse.py     # tester optælling af nye i ledelsen på gemte svar
├── analyse/                # forarbejde, ikke en del af API'et
│   ├── profilering.py      # profilering og rensning af datasættet
│   └── kald_bisview_api.py # test af det udleverede BisView-API
├── bc-extension/           # Business Central-extension (AL), se nedenfor
│   ├── app.json            # navn, version og objekt-ID'er
│   ├── src/                # tabeller, sider, sideudvidelser og codeunits
│   └── addin/              # risikomåleren i HTML/CSS/JavaScript
├── data/                   # CSV-filer (ignoreret af git, se Datafiler)
│   └── slank/              # slankt datasæt, som API'et bruger
├── cache/                  # lokale API-svar til test (ignoreret af git)
├── .env                    # API-nøgler (ignoreret af git, må aldrig committes)
└── requirements.txt
```

Lagene kalder kun nedad: `endpoints` → `service` → `data`, `beregninger` og
`cvr_klient`. Beregningerne kender intet til HTTP, og endpoint 2 bruger samme
service-funktion som endpoint 1, så nøgletal og score altid er ens.

## Kom i gang

1. Opret et virtuelt miljø, og installér afhængigheder:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Opret en `.env` i projektroden med:

   ```
   CVR_API_KEY=<nøgle til danskcvrapi.dk>
   BC_API_KEY=<selvvalgt nøgle, som kalderen skal sende i X-API-Key>
   ```

   Uden `CVR_API_KEY` virker API'et stadig, men ledelsesskift giver 0 point.
   Uden `BC_API_KEY` afviser API'et alle kald med 401.

3. Læg datafilerne i `data/` (se Datafiler).

4. Start API'et fra projektroden:

   ```bash
   uvicorn app.endpoints:app --reload
   ```

   Åbn http://127.0.0.1:8000/docs for at afprøve endpoints i browseren.
   Tryk **Authorize** og indtast værdien af `BC_API_KEY` først.
   Første opstart tager lidt tid, fordi CSV-filerne indlæses.

Kør altid kommandoer fra projektroden `3_sem_eksamen`, ikke inde fra `app/`.

## Endpoints

| Metode og sti | Beskrivelse |
| --- | --- |
| `GET /api/suppliers/{cvr}/kpis` | Nøgletal for én leverandør: soliditetsgrad, afkastningsgrad, likviditetsgrad, kortfristet gæld, egenkapital i % af bruttofortjeneste, sammenligning med branchemedian og branchens konkursrate |
| `GET /api/suppliers/{cvr}/risk-score` | Risikoscore 0-20 med farve (grøn 0-4, gul 5-11, rød 12-20), point pr. faktor og antal nye i ledelsen de seneste 3 år |

Alle kald skal have headeren `X-API-Key` med værdien af `BC_API_KEY`.

Svarkoder: `200` OK, `400` hvis CVR ikke er 8 cifre, `401` ved manglende eller
forkert API-nøgle, `404` hvis virksomheden ikke findes i datasættet.

Særlige regler i risikoscoren:

- **Knock-out:** status under konkurs, tvangsopløsning eller rekonstruktion,
  eller allerede opløst, giver altid 20 (rød).
- **Cash-pool:** solide virksomheder med overskud får højst 1 point for likviditet.
- **Ledelsesskift:** nye medlemmer i bestyrelse og direktion de seneste 3 år
  (0-1 = 0, 2-3 = 1, 4+ = 2 point). Fejler kaldet til danskcvrapi, gives 0 point,
  og scoren beregnes stadig. Scoren loftes ved 20.

## Drift på Azure

API'et kører på Azure App Service (Linux, plan B1, region Sweden Central).

- Startkommando: `uvicorn app.endpoints:app --host 0.0.0.0 --port 8000`
- `CVR_API_KEY` og `BC_API_KEY` er sat som miljøvariabler (App settings) i
  Azure, ikke i koden eller i repository'et.
- Det slanke datasæt i `data/slank/` deployes sammen med koden.
- Cachen for CVR-kald (24 timer) ligger i hukommelsen og nulstilles, når appen
  genstarter.

## Business Central-extension (HF-prototype)

Extensionen *BisView Leverandørrisiko* (version 1.3.0.1, objekt-ID 50100–50149)
viser leverandørens risikoscore i Business Central:

- **Risikomåleren** i højre side på kreditorkort, kreditorliste, købsordrer og
  siden Leverandørrisiko: score X/20, farve, opsummering, kontakt, åbne ordrer og
  forklaringen "Hvorfor X point?".
- **Leverandørrisiko:** egen side i menuen ved Kreditorer på rollecentrene.
- **Kolonner** med risiko på kreditorlisten og listen over købsordrer.
- **Forsidemodul** med ordrer hos risikoleverandører på rollen Administrator af
  kreditorer.
- **BisView opsætning:** API-adresse, API-nøgle, testforbindelse og demodata
  (27 demo-leverandører BV001–BV027).

API-nøglen indtastes på siden BisView opsætning og gemmes i BC's Isolated
Storage. Den står aldrig i koden.

### Publicering

1. Åbn mappen `bc-extension` i VS Code med udvidelsen *AL Language*.
2. Opret `.vscode/launch.json` med jeres eget Sandbox-miljø (filen er ignoreret
   af git), og kør *AL: Download symbols*.
3. Tryk Ctrl+F5 for at publicere til Sandbox.
4. I BC: Udvidelsesstyring → BisView Leverandørrisiko → slå *Tillad
   HttpClient-anmodninger* til.
5. Søg efter *BisView opsætning*, udfyld API-adresse og API-nøgle, og tryk
   *Test forbindelse* og derefter *Opret demodata*.

Symboler (`.alpackages/`), byggede `.app`-filer og `launch.json` er ignoreret af
git.

## Tests

Fra projektroden:

```bash
python3 -m tests.test_system
python3 -m tests.test_ledelse
```

`test_ledelse` bruger gemte svar i `cache/`. Hent dem først med
`save_cache()` i `app/cvr_klient.py`.

## Datafiler

`Finance.csv`, `CompanyInfo.csv`, `Companies.csv` og `MergetDatasaet.csv` er store
udleverede datafiler og er ignoreret i `.gitignore`. De ligger i `data/` lokalt og
afleveres sammen med resten af bilagene i WISEflow-zip'en. Det gælder også det
slanke datasæt i `data/slank/` og demo-leverandørernes logoer.

## Begrænsninger i prototypen

- Scoren bygger på ét regnskabsår og er et øjebliksbillede, ikke en forudsigelse.
- Ledelsesskift tæller kun nuværende medlemmer (`include_former=false`), fordi
  historik kræver en betalt plan hos danskcvrapi.dk.
- Cachen for CVR-kald ligger i hukommelsen og nulstilles, når serveren genstarter.
- BC-extensionen er kun testet i et Sandbox-miljø med CRONUS og demodata.
