# 3. semesterseksamen — OTARI / BisView

Eksamensprojekt på PBA i Økonomi og Informationsteknologi, 3. semester.
Case: OTARI ApS ønsker at udvikle BisView™ fra et supplement i kundespecifikke
løsninger til et selvstændigt digitalt produkt.

## Indhold i denne del

- `kald_bisview_api.py` — henter adgangstoken og kalder de 3 eksisterende GET-endpoints.
- `cache/` — lokale kopier af API-svarene (JSON), så API'et ikke belastes ved gentagne kørsler.
- `.env.example` — skabelon til klient-id og -secret. Den faktiske `.env` må ikke committes.

## Kom i gang

1. Opret et virtuelt miljø, og installér afhængigheder:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Kopiér `.env.example` til `.env`, og udfyld `CLIENT_ID` og `CLIENT_SECRET`
   (udleveres på Canvas / af underviser).

3. Kør scriptet fra projektroden:

   ```powershell
   python kald_bisview_api.py
   ```

## Endpoints

- `POST /eaaa/signin` — henter Bearer-token (grant_type: client_credentials).
- `GET /eaaa/companies/DK-11620094` — én virksomhed.
- `GET /eaaa/companies?maxSize=10&offset=33` — liste af virksomheder (pagination).
- `GET /eaaa/cvr/35669825/financials` — regnskabsdata for én virksomhed.

## Datafiler

`Companies.csv` og `Finance.csv` er store udleverede datafiler og er ignoreret
i `.gitignore`; de afleveres sammen med resten af bilagene i WISEflow-zip'en.
