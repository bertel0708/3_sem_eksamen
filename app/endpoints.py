import os
import secrets
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import APIKeyHeader
from app import service


load_dotenv()
API_NOEGLE = os.getenv("BC_API_KEY")
noegle_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def tjek_noegle(noegle: str = Security(noegle_header)):
    # Afvis hvis serveren mangler en nøgle, eller kalderen sender en forkert
    if not API_NOEGLE or not noegle or not secrets.compare_digest(noegle, API_NOEGLE):
        raise HTTPException(status_code=401, detail="Manglende eller forkert API-nøgle")

#""""""Start applikationen"""""""""""""
#""uvicorn app.endpoints:app --reload""
#""""""""""""""""""""""""""""""""""""""


app = FastAPI(
    title="BisView – leverandørrisiko",
    description="Nøgletal og risikoscore for leverandører ud fra CVR-nummer",
    dependencies=[Depends(tjek_noegle)],
)


def tjek_cvr(cvr: str):
    # Fælles validering for begge endpoints
    if not (cvr.isdigit() and len(cvr) == 8):
        raise HTTPException(status_code=400, detail="CVR skal være 8 cifre")



"""********** Endpoint 1 - Nøgletalberegning på CVR **********"""

@app.get("/api/suppliers/{cvr}/kpis")
def kpis(cvr: str):
    # Definerer en funktion som henter og beregner vores kpi'er
    # Første ting vi gør er at tjekke om cvr nummeret er inputtet som en 8 digit lang tal.
    tjek_cvr(cvr)
    #Derefter kører vi en try and except for at håndtere hvis kaldet skulle fejle. Vi kalder vores hent_kpis funktion fra vores service.py fil.
    try:
        return service.hent_kpis(cvr)
    except ValueError as fejl:
        raise HTTPException(status_code=404, detail=str(fejl))




"""********** Endpoint 2 - Risikoscoreberegning på CVR **********"""


@app.get("/api/suppliers/{cvr}/risk-score")
def risk_score(cvr: str):
    # Definerer en funktion som henter og beregner vores kpi'er
    # Første ting vi gør er at tjekke om cvr nummeret er inputtet som en 8 digit lang tal.
    tjek_cvr(cvr)
    #Derefter kører vi en try and except for at håndtere hvis kaldet skulle fejle. Vi kalder vores hent_risikoscore funktion fra vores service.py fil.
    try:
        return service.hent_risikoscore(cvr)
    except ValueError as fejl:
        raise HTTPException(status_code=404, detail=str(fejl))