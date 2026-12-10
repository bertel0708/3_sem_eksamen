# test af vores system, som er bygget op nu.
from app import service

def vis(titel, cvr):
    print(f"\n=== {titel} ({cvr})")
    try:
        print(service.hent_risikoscore(cvr))
    except ValueError as fejl:
        print("ValueError:", fejl) #Tester for fejl i vores ekterne api

# 1. Normal virksomhed med regnskab
vis("Normal", "10007062")

# 2. Under konkurs: skal give 20 / rød
vis("Knock-out", "34485216")                # MIGATRONIC A/S, UNDERKONKURS i CompanyInfo

# 3. CVR der ikke findes: skal give ValueError
vis("Findes ikke", "99999999")

# 4. Endpoint 1 og 2 skal give samme nøgletal
kpi = service.hent_kpis("10007062")
risiko = service.hent_risikoscore("10007062")
print("\nSamme nøgletal:", kpi == risiko["nøgletal"])