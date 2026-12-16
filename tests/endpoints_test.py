"""
Unittests til FastAPI-endpoints.

Kræver:  pip install pytest httpx
Kør fra projektets rodmappe:  python -m pytest -v
"""
import pytest
from fastapi.testclient import TestClient

from app import endpoints

GYLDIG_CVR = "12345678"
NOEGLE = "test-noegle"
HEADER = {"X-API-Key": NOEGLE}

KPI_SVAR = {"cvr": GYLDIG_CVR, "soliditetsgrad": 30.0}
RISIKO_SVAR = {"score": 3, "farve": "grøn"}


@pytest.fixture(autouse=True)
def saet_noegle(monkeypatch):
    """Overstyrer serverens nøgle, så testene ikke afhænger af .env."""
    monkeypatch.setattr(endpoints, "API_NOEGLE", NOEGLE)


@pytest.fixture
def client():
    return TestClient(endpoints.app)


@pytest.fixture
def fake_service(monkeypatch):
    """Erstatter service-funktionerne og husker hvad de blev kaldt med."""
    kald = {"kpis": [], "risiko": []}

    def hent_kpis(cvr):
        kald["kpis"].append(cvr)
        return KPI_SVAR

    def hent_risikoscore(cvr):
        kald["risiko"].append(cvr)
        return RISIKO_SVAR

    monkeypatch.setattr(endpoints.service, "hent_kpis", hent_kpis)
    monkeypatch.setattr(endpoints.service, "hent_risikoscore", hent_risikoscore)
    return kald


KPI_URL = "/api/suppliers/{}/kpis"
RISIKO_URL = "/api/suppliers/{}/risk-score"
ENDPOINTS = [KPI_URL, RISIKO_URL]


# ---------------------------------------------------------------- Succes
# Tester den glade vej for /kpis: status 200, svaret er det service
# returnerer, og service blev kaldt med det rigtige CVR.
def test_kpis_ok(client, fake_service):
    svar = client.get(KPI_URL.format(GYLDIG_CVR), headers=HEADER)
    assert svar.status_code == 200
    assert svar.json() == KPI_SVAR
    assert fake_service["kpis"] == [GYLDIG_CVR]


# Tester den glade vej for /risk-score: samme som ovenfor, men for
# det andet endpoint.
def test_risk_score_ok(client, fake_service):
    svar = client.get(RISIKO_URL.format(GYLDIG_CVR), headers=HEADER)
    assert svar.status_code == 200
    assert svar.json() == RISIKO_SVAR
    assert fake_service["risiko"] == [GYLDIG_CVR]


# ---------------------------------------------------------------- API-nøgle
# Tester at et kald helt uden X-API-Key header afvises med 401
# på begge endpoints.
@pytest.mark.parametrize("url", ENDPOINTS)
def test_mangler_noegle_giver_401(client, fake_service, url):
    svar = client.get(url.format(GYLDIG_CVR))
    assert svar.status_code == 401
    assert svar.json()["detail"] == "Manglende eller forkert API-nøgle"


# Tester at en forkert nøgle afvises med 401.
@pytest.mark.parametrize("url", ENDPOINTS)
def test_forkert_noegle_giver_401(client, fake_service, url):
    svar = client.get(url.format(GYLDIG_CVR), headers={"X-API-Key": "forkert"})
    assert svar.status_code == 401


# Tester at en tom nøgle (header sendt, men uden værdi) afvises med 401.
@pytest.mark.parametrize("url", ENDPOINTS)
def test_tom_noegle_giver_401(client, fake_service, url):
    svar = client.get(url.format(GYLDIG_CVR), headers={"X-API-Key": ""})
    assert svar.status_code == 401


# Tester at API'et er lukket, hvis serveren selv mangler BC_API_KEY.
# Ellers kunne en fejlkonfiguration give åben adgang.
@pytest.mark.parametrize("url", ENDPOINTS)
def test_server_uden_noegle_afviser_alt(client, fake_service, monkeypatch, url):
    monkeypatch.setattr(endpoints, "API_NOEGLE", None)
    svar = client.get(url.format(GYLDIG_CVR), headers=HEADER)
    assert svar.status_code == 401


# Tester at service aldrig kaldes, når nøglen er forkert,
# så ingen data hentes uden adgang.
@pytest.mark.parametrize("url", ENDPOINTS)
def test_service_kaldes_ikke_ved_forkert_noegle(client, fake_service, url):
    client.get(url.format(GYLDIG_CVR), headers={"X-API-Key": "forkert"})
    assert fake_service["kpis"] == [] and fake_service["risiko"] == []


# ---------------------------------------------------------------- CVR-validering
# Tester at ugyldige CVR-numre (forkert længde, bogstaver, mellemrum,
# fortegn) giver 400 med den rigtige fejltekst, og at service ikke kaldes.
@pytest.mark.parametrize("url", ENDPOINTS)
@pytest.mark.parametrize("cvr", [
    "1234567",      # for kort (7)
    "123456789",    # for lang (9)
    "abcdefgh",     # bogstaver
    "1234567a",     # blandet
    "1234 678",     # mellemrum
    "-1234567",     # fortegn
])
def test_ugyldigt_cvr_giver_400(client, fake_service, url, cvr):
    svar = client.get(url.format(cvr), headers=HEADER)
    assert svar.status_code == 400
    assert svar.json()["detail"] == "CVR skal være 8 cifre"
    assert fake_service["kpis"] == [] and fake_service["risiko"] == []


# Tester kendt svaghed: isdigit() accepterer ikke-ASCII cifre (fx
# arabisk-indiske). Markeret xfail, så testen ikke fejler nu, men
# begynder at "passere" når valideringen rettes.
@pytest.mark.xfail(reason="str.isdigit() accepterer også ikke-ASCII cifre, fx arabisk-indiske")
def test_ikke_ascii_cifre_afvises(client, fake_service):
    svar = client.get(KPI_URL.format("٠١٢٣٤٥٦٧"), headers=HEADER)
    assert svar.status_code == 400


# Tester rækkefølgen: API-nøglen tjekkes før CVR, så et ugyldigt CVR
# uden nøgle giver 401 og ikke 400 (afslører ikke valideringsregler).
def test_noegle_tjekkes_foer_cvr(client, fake_service):
    svar = client.get(KPI_URL.format("abc"))
    assert svar.status_code == 401


# ---------------------------------------------------------------- 404 fra service
# Tester at en ValueError fra service.hent_kpis bliver til 404, og at
# fejlteksten sendes videre som detail.
def test_kpis_ukendt_virksomhed_giver_404(client, monkeypatch):
    def fejl(cvr):
        raise ValueError(f"Virksomhed med CVR nr {cvr}, blev ikke fundet")
    monkeypatch.setattr(endpoints.service, "hent_kpis", fejl)

    svar = client.get(KPI_URL.format(GYLDIG_CVR), headers=HEADER)
    assert svar.status_code == 404
    assert GYLDIG_CVR in svar.json()["detail"]


# Tester det samme for /risk-score: ValueError fra service giver 404
# med den præcise fejltekst.
def test_risk_score_ukendt_virksomhed_giver_404(client, monkeypatch):
    def fejl(cvr):
        raise ValueError("ikke fundet")
    monkeypatch.setattr(endpoints.service, "hent_risikoscore", fejl)

    svar = client.get(RISIKO_URL.format(GYLDIG_CVR), headers=HEADER)
    assert svar.status_code == 404
    assert svar.json()["detail"] == "ikke fundet"


# ---------------------------------------------------------------- Routing
# Tester at en sti, der ikke findes, giver 404.
def test_ukendt_sti_giver_404(client, fake_service):
    assert client.get("/api/ukendt", headers=HEADER).status_code == 404


# Tester at endpoints kun tillader GET: POST giver 405 (Method Not Allowed).
@pytest.mark.parametrize("url", ENDPOINTS)
def test_post_er_ikke_tilladt(client, fake_service, url):
    assert client.post(url.format(GYLDIG_CVR), headers=HEADER).status_code == 405