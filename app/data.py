# data.py
# Læser datafilerne ÉN gang, når serveren starter.
# Alle andre filer importerer df, info og median_tabel herfra.

from pathlib import Path
import pandas as pd
from app.beregninger import lav_median_tabel

MAPPE = Path(__file__).parent.parent / "data" / "slank"

# Regnskabstal (long form: én række pr. CVR, felt og år)
df = pd.read_csv(MAPPE / "Finance.csv", dtype={"CVR": str}, sep=",", encoding="UTF-8-sig")

# Nyeste regnskab øverst, så henter() altid tager det nyeste år
df = df.sort_values("SlutDato", ascending=False)

# Stamdata: branche, status osv.
info = pd.read_csv(MAPPE / "CompanyInfo.csv", dtype={"CVRNo": str}, sep=";", encoding="UTF-8-sig")

# Branchens median-soliditet, beregnet én gang
median_tabel = lav_median_tabel(df, info)