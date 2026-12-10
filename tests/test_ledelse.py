# test_ledelse.py
import json
from pathlib import Path
from app.beregninger import nye_bestyrelsesmedlemmer, point_ledelsesskift


CACHE = Path(__file__).parent.parent / "cache"

for filnavn in ["roller_ao.json", "roller_stark.json"]:      # <- ret til jeres filnavne
    with open(CACHE / filnavn, encoding="utf-8") as f:
        data = json.load(f)

    # Rå svar er en dict med "management", det gemte er allerede listen
    roller = data["management"] if isinstance(data, dict) else data

    antal = nye_bestyrelsesmedlemmer(roller)
    print(filnavn)
    print("  personer i alt:", len(roller))
    print("  nye seneste 3 år:", antal)
    print("  point:", point_ledelsesskift(antal))
    for r in roller:
        print("   ", r.get("name"), r.get("valid_from"))   # se selv om tallet passer