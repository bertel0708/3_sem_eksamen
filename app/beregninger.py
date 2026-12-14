import pandas as pd
import math
import statistics as sts
from datetime import date, timedelta

def henter(cvr, navn, df):      #Bruges til at hente data fra Finance filen, fordi den er i long form
    raekke = df[(df["CVR"] == cvr) & (df["LocalName"] == navn)]
    if len(raekke) == 0:
        return None
    return raekke["Value"].iloc[0]


""" **********Branche Median Opslagstabel********** """

def lav_median_tabel(finance, info):
    EK = finance[finance["LocalName"] == "Equity"][["CVR", "Value"]]
    AS = finance[finance["LocalName"] == "Assets"][["CVR", "Value"]]
    tal = EK.merge(AS, on="CVR", suffixes=("_EK", "_AS"))
    tal["soliditet"] = tal["Value_EK"] / tal["Value_AS"] * 100
    tal = tal.merge(info[["CVRNo", "BrancheKode"]], left_on="CVR", right_on="CVRNo")
    return tal.groupby("BrancheKode")["soliditet"].median()


""" **********Soliditetsgrad********** """

def soliditetsgrad(cvr, df):

    EK = henter(cvr,"Equity", df)   #Henter Egekapital data fra Finance ved brug at hjælperen
    AS = henter(cvr,"Assets", df)   #Henter Aktiver data fra Finance ved brug at hjælperen

    if AS == 0 or pd.isna(EK) or pd.isna(AS):   #Håndterer hvis der er manglende værdier eller 0
        return None
    
    return round(EK / AS * 100, 1)  #Beregningen af Soliditetsgraden

# print(f"Soliditetsgrad: {soliditetsgrad("58218928", df)}")  




""" **********Afkastningsgrad********** """

def afkast (cvr, df):

    RET = henter(cvr, "ProfitLoss", df)                             #Resultat
    AS = henter(cvr, "Assets", df)                                  #Aktiver

    if AS == 0 or pd.isna(RET) or pd.isna(AS):
        return None

    return round(RET / AS * 100, 1)     #Beregningen af ROA

# print(f"ROA: {afkast("58218928", df)}")




""" **********Likviditetsgrad********** """

def likvidi (cvr, df):

    L = henter(cvr,"CashAndCashEquivalents", df)                       #Likvide beholdninger
    KG = henter(cvr,"ShorttermLiabilitiesOtherThanProvisions", df)     #Kortsigtede forpligtelser

    if KG == 0 or pd.isna(L) or pd.isna(KG):
        return None

    return round(L / KG * 100, 1)

# print(f"Likviditetsgrad: {likvidi("58218928",df)}")




""" **********Kortfristet gældspres********** """

def kortfrist(cvr, df):

    KG = henter(cvr,"ShorttermLiabilitiesOtherThanProvisions", df)     #Kortsigtede forpligtelser
    AS = henter(cvr, "Assets", df)                                     #Aktiver

    if AS == 0 or pd.isna(AS) or pd.isna(KG):
        return None

    return round(KG / AS * 100, 1)

# print(f"Kortfristet gældspres: {kortfrist("58218928",df)}")



""" **********Branchens Konkursrate********** """

def konkursrate(cvr,df):
    Problem_status = ["UNDERKONKURS", "OPLØSTEFTERKONKURS",             #Definere de statuser som vi ser om værende problematiske
        "UNDERTVANGSOPLØSNING", "TVANGSOPLØST",
        "UNDERREKONSTRUKTION"]

    raekke = df[df["CVRNo"] == cvr]                         #Håndterer fejl, hvis ikke CVR nummeret findes, så de kan køre uden dette tal.
    if len(raekke) == 0:
        return None

    branche = df[df["CVRNo"] == cvr]["BrancheKode"].iloc[0]           #Henter branchekoden fra virksomhedens CVR nummer
    i_branchen = df[df["BrancheKode"] == branche]                   #Henter alle virksomheder indenfor samme branchekode
    problem = i_branchen[i_branchen["status"].isin(Problem_status)]     #Henter alle virksomheder i branchen der er under problem status

    return round(len(problem) / len(i_branchen) * 100, 2)               #Laver beregningen, hvor vi finder hvor stor en andel af branchens virksomheder der er gået konkurs.

# print(f"Konkursrate i branchen: {konkursrate("58218928",info)}")

""" **********Egenkapital i % af BF********** """

def egenkapital_brutto(cvr, df):
    EK = henter(cvr, "Equity", df)                  #Egenkapital
    BF = henter(cvr, "GrossProfitLoss", df)         #bruttofortjeneste
    if pd.isna(EK) or pd.isna(BF) or BF <= 0:
        return None
    return round(EK / BF * 100, 1)                  # egenkapital i % af bruttofortjenesten



""" **********Branche sammenligning********** """

def branche_sammenligning(cvr, finance, info, median_tabel):
    sol = soliditetsgrad(cvr, finance)              #Henter soliditetsgraden
    raekke = info[info["CVRNo"] == cvr]
    if sol is None or len(raekke) == 0:             #Håndterer hvis der mangler en soliditetsgrad i vores 
        return None
    median = median_tabel.get(raekke["BrancheKode"].iloc[0])
    if median is None:
        return None
    return round(sol - median, 1)   # negativ = under branchens median



""" **********Nøgletal i en********** """

def nøgletal(cvr, df,info, median_tabel):
    virksomhed = df[df["CVR"]== cvr]    #Finder virksomheden på CVR

    if len(virksomhed) == 0:            #Håndterer hvis virksomheden ikke findes
        raise ValueError(f"Virksomhed med CVR nr {cvr}, blev ikke fundet")

    return {"cvr": cvr,
            "soliditetsgrad": soliditetsgrad(cvr, df),
            "afkastningsgrad": afkast(cvr, df),
            "likviditetsgrad": likvidi(cvr, df),
            "kortfristet gæld": kortfrist(cvr, df),
            "branchens konkursrate": konkursrate(cvr, info),
            "egenkapital i % af bruttofortjeneste": egenkapital_brutto(cvr, df),
            "over/under branchemedian": branche_sammenligning(cvr, df, info, median_tabel)
            }


""" **********Score EK********** """
def point_egenkapital(sol, ekbf):
    GRAENSE_EKBF = 50   #Grænse som betyder at virksomheden skal kunne dække 6 måneders omsætning, med deres egenkapital 
    # 0-5 point. Negativ egenkapital (soliditet under 0) giver flest point,
    # og jo mere negativ, jo flere. En lav positiv egenkapital
    # i forhold til bruttofortjenesten giver 1 point.
    if sol is None: return 3
    if sol is not None and sol < -50: return 5
    if sol is not None and sol < -10: return 4
    if sol is not None and sol < 0:   return 3
    if ekbf is not None and ekbf < GRAENSE_EKBF: return 1
    return 0


""" **********Score Underskud********** """
def point_underskud(afk):
    # 0-4 point ud fra afkastningsgraden (resultat i % af aktiverne).
    # Jo større underskuddet er i forhold til virksomhedens størrelse, jo flere point.
    if afk is None: return 2
    if afk < -20: return 4
    if afk < -10: return 3
    if afk < -5:  return 2
    if afk < 0:   return 1
    return 0


""" **********Score Sol********** """
def point_soliditet(sol):
    # 0-3 point. Lav soliditetsgrad betyder lille buffer mod tab.
    if sol is None: return 2
    if sol < 10: return 3
    if sol < 20: return 2
    if sol < 30: return 1
    return 0


""" **********Score Likvidi********** """
def point_likviditet(lik, sol, afk):
    # 0-4 point. Få likvide midler i forhold til kortfristet gæld giver flest point.
    # Cash-pool-reglen: solide virksomheder med overskud får højst 1 point,
    # fordi koncernselskaber ofte har pengene i en fælles koncernkasse.
    if lik is None: p = 3
    elif lik < 5: p = 4
    elif lik < 10: p = 3
    elif lik < 25: p = 2
    elif lik < 50: p = 1
    else: p = 0
    if sol is not None and sol >= 30 and afk is not None and afk > 0:
        p = min(p, 1)
    return p


""" **********Score Branchesammenligning********** """
def point_branche(sol, diff):
    # 0-2 point. Soliditet under halvdelen af branchens median giver 2 point,
    # og soliditet under medianen giver 1 point. diff = soliditet minus median.
    if sol is None or diff is None: return 1
    median = sol - diff
    if sol < median / 2: return 2
    if diff < 0: return 1
    return 0


""" **********Score KG********** """
def point_kortfristet(kg):
    # 0-2 point. Kortfristet gæld i % af aktiverne. Høj kortfristet gæld
    # betyder, at meget skal betales snart.
    if kg is None: return 1
    if kg >= 100: return 2
    if kg >= 70:  return 1
    return 0

""" **********Ændringer i bestyrelsen********** """

def nye_bestyrelsesmedlemmer(roller):
    #starter med at tjekke om vores lise af roller er uden værdier
    if roller == None:
        return None

    #Sætter en grænse på dags dato og 3 år tilbage
    graense = date.today() - timedelta(days=3 * 365)
    nye_personer = set()                # set = samme person tælles kun én gang

    for r in roller:
        start = r.get("valid_from")
        if not start:
            continue                    # ingen dato: spring over

        if date.fromisoformat(start[:10]) >= graense:
            nye_personer.add(r.get("name"))    # <- ret til jeres felt for navn/person-id

    return len(nye_personer)


""" **********Score Ledelsesskift********** """

def point_ledelsesskift(antal):
    # 0-2 point. Mange nye i ledelsen kan være tegn på uro.
    if antal is None: return 0          # kaldet fejlede: scoren virker stadig
    if antal >= 4: return 2
    if antal >= 2: return 1
    return 0

""" **********Risiko score********** """

def risikoscore(n, udskiftning_ledelse):
    # Lægger pointene fra alle nøgletal sammen til en score på 0-20
    # og giver en farve: grøn 0-4, gul 5-11, rød 12-20.
    detaljer = {
        "egenkapital": point_egenkapital(n["soliditetsgrad"], n["egenkapital i % af bruttofortjeneste"]),
        "underskud": point_underskud(n["afkastningsgrad"]),
        "soliditet": point_soliditet(n["soliditetsgrad"]),
        "likviditet": point_likviditet(n["likviditetsgrad"], n["soliditetsgrad"], n["afkastningsgrad"]),
        "branche": point_branche(n["soliditetsgrad"], n["over/under branchemedian"]),
        "kortfristet gæld": point_kortfristet(n["kortfristet gæld"]),
        "ledelsesskift": point_ledelsesskift(udskiftning_ledelse),
    }
    score = min(20, sum(detaljer.values()))      # loft ved 20
    farve = "grøn" if score <= 4 else "gul" if score <= 11 else "rød"
    return {"score": score, "farve": farve, "point": detaljer}
    








