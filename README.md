# 3. semesterseksamen — OTARI / BisView

Eksamensprojekt på PBA i Økonomi og Informationsteknologi, 3. semester.
Case: OTARI ApS ønsker at udvikle BisView™ fra et supplement i kundespecifikke
løsninger til et selvstændigt digitalt produkt.

Denne del er en prototype på et API, der vurderer leverandørrisiko ud fra et
CVR-nummer: seks nøgletal fra seneste årsregnskab, en risikoscore fra 0 til 20
med farve og et tillæg for skift i ledelsen hentet fra danskcvrapi.dk.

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
├── data/                   # CSV-filer (ignoreret af git, se Datafiler)
├── cache/                  # lokale API-svar til test (ignoreret af git)
├── .env                    # API-nøgler (ignoreret af git)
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
   ```

   Uden nøgle virker API'et stadig, men ledelsesskift giver 0 point.

3. Læg datafilerne i `data/` (se Datafiler).

4. Start API'et fra projektroden:

   ```bash
   uvicorn app.endpoints:app --reload
   ```

   Åbn http://127.0.0.1:8000/docs for at afprøve endpoints i browseren.
   Første opstart tager lidt tid, fordi CSV-filerne indlæses.

Kør altid kommandoer fra projektroden `3_sem_eksamen`, ikke inde fra `app/`.

## Endpoints

| Metode og sti | Beskrivelse |
| --- | --- |
| `GET /api/suppliers/{cvr}/kpis` | Nøgletal for én leverandør: soliditetsgrad, afkastningsgrad, likviditetsgrad, kortfristet gæld, egenkapital i % af bruttofortjeneste, sammenligning med branchemedian og branchens konkursrate |
| `GET /api/suppliers/{cvr}/risk-score` | Risikoscore 0-20 med farve (grøn 0-4, gul 5-11, rød 12-20), point pr. faktor og antal nye i ledelsen de seneste 3 år |

Svarkoder: `200` OK, `400` hvis CVR ikke er 8 cifre, `404` hvis virksomheden
ikke findes i datasættet.

Særlige regler i risikoscoren:

- **Knock-out:** status under konkurs, tvangsopløsning eller rekonstruktion,
  eller allerede opløst, giver altid 20 (rød).
- **Cash-pool:** solide virksomheder med overskud får højst 1 point for likviditet.
- **Ledelsesskift:** nye medlemmer i bestyrelse og direktion de seneste 3 år
  (0-1 = 0, 2-3 = 1, 4+ = 2 point). Fejler kaldet til danskcvrapi, gives 0 point,
  og scoren beregnes stadig. Scoren loftes ved 20.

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
afleveres sammen med resten af bilagene i WISEflow-zip'en.

## Begrænsninger i prototypen

- Scoren bygger på ét regnskabsår og er et øjebliksbillede, ikke en forudsigelse.
- Ledelsesskift tæller kun nuværende medlemmer (`include_former=false`), fordi
  historik kræver en betalt plan hos danskcvrapi.dk.
- Cachen for CVR-kald ligger i hukommelsen og nulstilles, når serveren genstarter.
