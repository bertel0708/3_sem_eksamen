"""
Unittests til risikoscore-koden.

Kør fra projektets rodmappe:  python -m pytest -v
Importen nedenfor skal matche din mappestruktur (app/beregning.py).
"""
from datetime import date, timedelta

import pandas as pd
import pytest

from app import beregning as r


# ---------------------------------------------------------------- Testdata
def lav_finance(data):
    """data = {cvr: {LocalName: Value}} -> long form som i Finance-filen."""
    rows = [
        {"CVR": cvr, "LocalName": navn, "Value": v}
        for cvr, felter in data.items()
        for navn, v in felter.items()
    ]
    return pd.DataFrame(rows)


@pytest.fixture
def finance():
    return lav_finance({
        # "1" = sund virksomhed
        "1": {"Equity": 300, "Assets": 1000, "ProfitLoss": 50,
              "CashAndCashEquivalents": 100,
              "ShorttermLiabilitiesOtherThanProvisions": 200,
              "GrossProfitLoss": 400},
        # "2" = dårlig virksomhed
        "2": {"Equity": -600, "Assets": 1000, "ProfitLoss": -250,
              "CashAndCashEquivalents": 10,
              "ShorttermLiabilitiesOtherThanProvisions": 1000,
              "GrossProfitLoss": 100},
        "3": {"Assets": 0},                                  # aktiver = 0
        "4": {"Equity": 100, "Assets": 200},                 # anden branche
        "6": {"Equity": float("nan"), "Assets": 100},        # manglende værdi
        "7": {"Equity": 100, "GrossProfitLoss": -10},        # negativ BF
        "8": {"Equity": 1, "Assets": 3},                     # afrunding
    })


@pytest.fixture
def info():
    return pd.DataFrame({
        "CVRNo": ["1", "2", "3", "4", "5"],
        "BrancheKode": ["A", "A", "A", "B", "A"],
        "status": ["NORMAL", "UNDERKONKURS", "NORMAL", "NORMAL", "TVANGSOPLØST"],
    })


@pytest.fixture
def median_tabel(finance, info):
    return r.lav_median_tabel(finance, info)


# ---------------------------------------------------------------- henter
# Tester at hjælperen finder den rigtige værdi i long form-tabellen.
def test_henter_finder_vaerdi(finance):
    assert r.henter("1", "Equity", finance) == 300


# Tester at hjælperen returnerer None (og ikke fejler), når posten
# eller virksomheden ikke findes.
def test_henter_returnerer_none_hvis_mangler(finance):
    assert r.henter("1", "FindesIkke", finance) is None
    assert r.henter("999", "Equity", finance) is None


# ---------------------------------------------------------------- median
# Tester at branchens median-soliditet beregnes rigtigt pr. branchekode:
# A = median af 30 og -60, B = kun én virksomhed.
def test_median_tabel(median_tabel):
    assert median_tabel["A"] == -15.0
    assert median_tabel["B"] == 50.0


# ---------------------------------------------------------------- nøgletal
# Tester soliditetsgrad (egenkapital / aktiver * 100) og at resultatet
# afrundes til 1 decimal (1/3 -> 33.3).
def test_soliditetsgrad(finance):
    assert r.soliditetsgrad("1", finance) == 30.0
    assert r.soliditetsgrad("8", finance) == 33.3


# Tester at soliditetsgrad giver None ved aktiver = 0 ("3"),
# manglende værdi/NaN ("6") og ukendt CVR ("999").
@pytest.mark.parametrize("cvr", ["3", "6", "999"])
def test_soliditetsgrad_none(finance, cvr):
    assert r.soliditetsgrad(cvr, finance) is None


# Tester afkastningsgrad (resultat / aktiver * 100) for overskud og
# underskud, samt None når aktiver = 0.
def test_afkast(finance):
    assert r.afkast("1", finance) == 5.0
    assert r.afkast("2", finance) == -25.0
    assert r.afkast("3", finance) is None


# Tester likviditetsgrad (likvide / kortfristet gæld * 100) og None
# når virksomheden ikke findes.
def test_likviditet(finance):
    assert r.likvidi("1", finance) == 50.0
    assert r.likvidi("2", finance) == 1.0
    assert r.likvidi("999", finance) is None


# Tester kortfristet gældspres (kortfristet gæld / aktiver * 100)
# og None når aktiver = 0.
def test_kortfrist(finance):
    assert r.kortfrist("1", finance) == 20.0
    assert r.kortfrist("2", finance) == 100.0
    assert r.kortfrist("3", finance) is None


# Tester egenkapital i % af bruttofortjeneste, og at None returneres
# når bruttofortjenesten er negativ ("7") eller virksomheden mangler.
def test_egenkapital_brutto(finance):
    assert r.egenkapital_brutto("1", finance) == 75.0
    assert r.egenkapital_brutto("2", finance) == -600.0
    assert r.egenkapital_brutto("7", finance) is None
    assert r.egenkapital_brutto("999", finance) is None


# Tester branchens konkursrate: 2 af 4 virksomheder i branche A har
# problemstatus (50 %), ingen i B (0 %), og None ved ukendt CVR.
def test_konkursrate(info):
    assert r.konkursrate("1", info) == 50.0
    assert r.konkursrate("4", info) == 0.0
    assert r.konkursrate("999", info) is None


# Tester forskellen til branchens median (positiv = over, negativ = under)
# og None når soliditet eller virksomhed mangler.
def test_branche_sammenligning(finance, info, median_tabel):
    assert r.branche_sammenligning("1", finance, info, median_tabel) == 45.0
    assert r.branche_sammenligning("2", finance, info, median_tabel) == -45.0
    assert r.branche_sammenligning("3", finance, info, median_tabel) is None
    assert r.branche_sammenligning("999", finance, info, median_tabel) is None


# Tester at nøgletal() samler alle beregninger i én dictionary
# med de rigtige nøgler og værdier.
def test_noegletal_samlet(finance, info, median_tabel):
    n = r.nøgletal("1", finance, info, median_tabel)
    assert n == {
        "cvr": "1",
        "soliditetsgrad": 30.0,
        "afkastningsgrad": 5.0,
        "likviditetsgrad": 50.0,
        "kortfristet gæld": 20.0,
        "branchens konkursrate": 50.0,
        "egenkapital i % af bruttofortjeneste": 75.0,
        "over/under branchemedian": 45.0,
    }


# Tester at nøgletal() kaster ValueError, hvis CVR ikke findes i finance.
def test_noegletal_ukendt_cvr_giver_valueerror(finance, info, median_tabel):
    with pytest.raises(ValueError):
        r.nøgletal("999", finance, info, median_tabel)


# ---------------------------------------------------------------- point
# Tester pointgivning for egenkapital (0-5) ved hver grænse:
# negativ soliditet giver mest, lav EK ift. bruttofortjeneste giver 1,
# og manglende soliditet giver 3 som forsigtig default.
@pytest.mark.parametrize("sol, ekbf, forventet", [
    (None, None, 3),
    (-60, 0, 5),
    (-50, 0, 4),      # grænse: ikke < -50
    (-10.1, 0, 4),
    (-10, 0, 3),      # grænse: ikke < -10
    (-0.1, 0, 3),
    (0, 49, 1),       # positiv EK, lav ift. BF
    (0, 50, 0),       # grænse: ikke < 50
    (10, None, 0),
])
def test_point_egenkapital(sol, ekbf, forventet):
    assert r.point_egenkapital(sol, ekbf) == forventet


# Tester pointgivning for underskud (0-4) ud fra afkastningsgrad.
# Jo større underskud, jo flere point. None giver 2.
@pytest.mark.parametrize("afk, forventet", [
    (None, 2), (-20.1, 4), (-20, 3), (-10.1, 3), (-10, 2),
    (-5.1, 2), (-5, 1), (-0.1, 1), (0, 0), (15, 0),
])
def test_point_underskud(afk, forventet):
    assert r.point_underskud(afk) == forventet


# Tester pointgivning for soliditet (0-3): lav soliditet = flere point.
# Grænserne ligger ved 10, 20 og 30. None giver 2.
@pytest.mark.parametrize("sol, forventet", [
    (None, 2), (-5, 3), (9.9, 3), (10, 2), (19.9, 2),
    (20, 1), (29.9, 1), (30, 0), (80, 0),
])
def test_point_soliditet(sol, forventet):
    assert r.point_soliditet(sol) == forventet


# Tester pointgivning for likviditet (0-4) ved hver grænse, samt
# cash-pool-reglen: solide virksomheder (sol >= 30) med overskud (afk > 0)
# får højst 1 point. Reglen må ikke slå til, hvis en af betingelserne
# ikke er opfyldt, og må ikke øge point.
@pytest.mark.parametrize("lik, sol, afk, forventet", [
    (None, None, None, 3),
    (4.9, None, None, 4),
    (5, None, None, 3),
    (10, None, None, 2),
    (25, None, None, 1),
    (50, None, None, 0),
    # cash-pool-reglen: sol >= 30 og afk > 0 -> max 1 point
    (1, 30, 1, 1),
    (1, 29.9, 1, 4),      # sol for lav
    (1, 30, 0, 4),        # afk skal være > 0
    (1, 30, None, 4),
    (30, 40, 5, 1),       # allerede 1, forbliver 1
    (60, 40, 5, 0),       # allerede 0, forbliver 0
])
def test_point_likviditet(lik, sol, afk, forventet):
    assert r.point_likviditet(lik, sol, afk) == forventet


# Tester pointgivning for branchesammenligning (0-2):
# 2 point hvis soliditet er under halvdelen af medianen, 1 point hvis
# under medianen, 0 hvis over. Manglende data giver 1.
@pytest.mark.parametrize("sol, diff, forventet", [
    (None, None, 1),
    (10, None, 1),
    (None, 5, 1),
    (30, 45, 0),       # over median
    (10, -5, 1),       # median 15, under men ikke under halvdelen
    (5, -15, 2),       # median 20, under halvdelen
    (-60, -45, 2),
])
def test_point_branche(sol, diff, forventet):
    assert r.point_branche(sol, diff) == forventet


# Tester pointgivning for kortfristet gæld (0-2): 100 % eller mere = 2,
# 70-99 % = 1, under 70 % = 0. None giver 1.
@pytest.mark.parametrize("kg, forventet", [
    (None, 1), (100, 2), (150, 2), (99.9, 1), (70, 1), (69.9, 0), (0, 0),
])
def test_point_kortfristet(kg, forventet):
    assert r.point_kortfristet(kg) == forventet


# Tester pointgivning for ledelsesskift (0-2): 4+ nye = 2, 2-3 nye = 1,
# 0-1 = 0. None (fejlet kald) giver 0, så scoren stadig virker.
@pytest.mark.parametrize("antal, forventet", [
    (None, 0), (0, 0), (1, 0), (2, 1), (3, 1), (4, 2), (10, 2),
])
def test_point_ledelsesskift(antal, forventet):
    assert r.point_ledelsesskift(antal) == forventet


# ---------------------------------------------------------------- bestyrelse
def _rolle(navn, dage_siden):
    """Rolle med valid_from = for X dage siden (uafhængig af dagens dato)."""
    return {"name": navn, "valid_from": (date.today() - timedelta(days=dage_siden)).isoformat()}


# Tester at None ind (roller kunne ikke hentes) giver None ud.
def test_bestyrelse_none_giver_none():
    assert r.nye_bestyrelsesmedlemmer(None) is None


# Tester at en tom rolleliste giver 0 og ikke fejl.
def test_bestyrelse_tom_liste():
    assert r.nye_bestyrelsesmedlemmer([]) == 0


# Tester at kun personer med startdato inden for de seneste 3 år tælles.
def test_bestyrelse_taeller_kun_nye():
    roller = [_rolle("Anna", 30), _rolle("Bo", 500), _rolle("Carl", 5 * 365)]
    assert r.nye_bestyrelsesmedlemmer(roller) == 2


# Tester at en person med flere roller kun tælles én gang (set).
def test_bestyrelse_samme_person_tælles_én_gang():
    roller = [_rolle("Anna", 30), _rolle("Anna", 60)]
    assert r.nye_bestyrelsesmedlemmer(roller) == 1


# Tester at roller uden startdato (mangler, None eller tom streng)
# springes over uden at give fejl.
def test_bestyrelse_springer_over_uden_dato():
    roller = [{"name": "Anna"}, {"name": "Bo", "valid_from": None},
              {"name": "Carl", "valid_from": ""}, _rolle("Dorte", 10)]
    assert r.nye_bestyrelsesmedlemmer(roller) == 1


# Tester selve datogrænsen: præcis 3*365 dage siden tæller med (>=),
# én dag ældre tæller ikke.
def test_bestyrelse_graense_er_inklusiv():
    assert r.nye_bestyrelsesmedlemmer([_rolle("Anna", 3 * 365)]) == 1
    assert r.nye_bestyrelsesmedlemmer([_rolle("Anna", 3 * 365 + 1)]) == 0


# Tester at datoer med klokkeslæt (fx "2024-01-01T00:00:00") også
# læses korrekt, fordi koden kun bruger de første 10 tegn.
def test_bestyrelse_accepterer_datetime_streng():
    start = (date.today() - timedelta(days=10)).isoformat() + "T00:00:00"
    assert r.nye_bestyrelsesmedlemmer([{"name": "Anna", "valid_from": start}]) == 1


# ---------------------------------------------------------------- risikoscore
# Tester en sund virksomhed fra start til slut: alle point er 0,
# samlet score 0 og farven er grøn.
def test_risikoscore_groen(finance, info, median_tabel):
    n = r.nøgletal("1", finance, info, median_tabel)
    res = r.risikoscore(n, 0)
    assert res["score"] == 0
    assert res["farve"] == "grøn"
    assert all(p == 0 for p in res["point"].values())


# Tester en dårlig virksomhed: point pr. kategori er rigtige, den rå sum
# er 22, men scoren lofter ved 20, og farven er rød.
def test_risikoscore_roed_og_loft_ved_20(finance, info, median_tabel):
    n = r.nøgletal("2", finance, info, median_tabel)
    res = r.risikoscore(n, 4)
    assert res["point"] == {
        "egenkapital": 5, "underskud": 4, "soliditet": 3, "likviditet": 4,
        "branche": 2, "kortfristet gæld": 2, "ledelsesskift": 2,
    }
    assert sum(res["point"].values()) == 22   # rå sum
    assert res["score"] == 20                 # capped
    assert res["farve"] == "rød"


# Tester farvegrænserne: grøn 0-4, gul 5-11, rød 12-20. Point-funktionerne
# stubbes, så en bestemt samlet score kan tvinges frem.
@pytest.mark.parametrize("score, farve", [
    (0, "grøn"), (4, "grøn"), (5, "gul"), (11, "gul"), (12, "rød"), (20, "rød"),
])
def test_risikoscore_farvegraenser(monkeypatch, score, farve):
    for navn in ["egenkapital", "underskud", "soliditet", "likviditet",
                 "branche", "kortfristet", "ledelsesskift"]:
        monkeypatch.setattr(r, f"point_{navn}", lambda *a, **k: 0)
    monkeypatch.setattr(r, "point_egenkapital", lambda *a, **k: score)
    n = {"soliditetsgrad": 0, "egenkapital i % af bruttofortjeneste": 0,
         "afkastningsgrad": 0, "likviditetsgrad": 0,
         "over/under branchemedian": 0, "kortfristet gæld": 0}
    assert r.risikoscore(n, 0)["farve"] == farve