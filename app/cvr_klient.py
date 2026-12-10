import requests
import os
import json
import time
from pathlib import Path                     
from dotenv import load_dotenv

# Henter de nuværende roller (bestyrelse, direktion osv.) for et CVR fra danskcvrapi.dk.
# Den henter KUN data. Optælling og point ligger i beregninger.py.

CACHE_MAPPE = Path(__file__).parent.parent / "cache"     # NY: 3_sem_eksamen/cache

def save_cache(data, filename):
    os.makedirs(CACHE_MAPPE, exist_ok=True)                              
    with open(CACHE_MAPPE / f"{filename}.json", "w", encoding="utf-8") as f:   
        json.dump(data, f, ensure_ascii=False, indent=4)

load_dotenv()
API_NOEGLE = os.getenv("CVR_API_KEY")
BASE_URL = "https://api.danskcvrapi.dk/v1/companies"

_cache = {}                      # cvr -> (tidspunkt, roller)
CACHE_SEKUNDER = 24 * 60 * 60    # hent højst én gang i døgnet pr. CVR


def hent_roller(cvr):
    """Returnerer en liste af nuværende roller, eller None hvis kaldet fejler."""

    # 1. Har vi et svar, der er under 24 timer gammelt? Så brug det.
    nu = time.time()
    if cvr in _cache and nu - _cache[cvr][0] < CACHE_SEKUNDER:
        return _cache[cvr][1]

    # 2. Uden nøgle giver det ingen mening at kalde
    if not API_NOEGLE:
        return None

    # 3. Kald API'et. Alt, der kan gå galt, giver None, så scoren stadig virker.
    try:
        svar = requests.get(
            f"{BASE_URL}/{cvr}/roles",
            headers={"Authorization": f"Bearer {API_NOEGLE}"},
            params={"include_former": "false"},   # true kræver betalt plan
            timeout=5,
        )
        if svar.status_code != 200:
            return None
        data = svar.json()
        # save_cache(data, "roller_raa")   # TEMP: see the raw response
    except (requests.RequestException, ValueError):
        return None

    # 4. gemmer vores data fra det api-kald vi har i en ny variabel som hedder "roller"
    roller = data if isinstance(data, list) else data.get("management", [])

    # 5. Gem i cachen og returner
    _cache[cvr] = (nu, roller)
    return roller

# if __name__ == "__main__":
    # roller = hent_roller("")
    # print(roller)
    # if roller is not None:
    #     save_cache(roller, "roller")