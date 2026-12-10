# Limen mellem lagene: henter data, kalder beregninger og CVR-klienten.
# Ved intet om HTTP, så den kan testes direkte.

from app.data import df, info, median_tabel
from app.beregninger import nøgletal, risikoscore, nye_bestyrelsesmedlemmer
from app.cvr_klient import hent_roller       

KNOCKOUT = ["UNDERKONKURS", "UNDERTVANGSOPLØSNING", "UNDERREKONSTRUKTION", "TVANGSOPLØST"]


def hent_kpis(cvr):
    # Endpoint 1. Kaster ValueError, hvis CVR ikke findes (routen giver 404)
    return nøgletal(cvr, df, info, median_tabel)


def hent_status(cvr):
    raekke = info[info["CVRNo"] == cvr]
    if len(raekke) == 0:
        return None
    return str(raekke["status"].iloc[0]).strip().upper()


def hent_risikoscore(cvr):
    # Endpoint 2
    kpi = hent_kpis(cvr)                 # samme tal som endpoint 1
    status = hent_status(cvr)

    # Knock-out: under konkurs eller allerede opløst = 20, rød
    if status and (status in KNOCKOUT or status.startswith("OPLØST")):
        return {"cvr": cvr, "score": 20, "farve": "rød",
                "begrundelse": f"Virksomhedens status er {status}",
                "nøgletal": kpi}

    roller = hent_roller(cvr)            # None, hvis kaldet fejler
    antal = nye_bestyrelsesmedlemmer(roller)

    resultat = risikoscore(kpi, antal)
    resultat["cvr"] = cvr
    resultat["status"] = status
    resultat["nye i ledelsen (3 år)"] = antal
    resultat["nøgletal"] = kpi
    return resultat

