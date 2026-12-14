"""Metadane dodatków ze Scryfall (data premiery do testu czasowego).

Pełna tabela kart (cechy X) powstaje w zadaniu 6; tutaj tylko daty premier.
Scryfall prosi o nagłówki User-Agent i Accept oraz o odstęp ok. 100 ms między zapytaniami.
"""
from __future__ import annotations

import time

import pandas as pd
import requests

from src.data.sets import MagicSet

API = "https://api.scryfall.com/sets/{code}"
HEADERS = {"User-Agent": "tempo-limited-mtg/0.1 (thesis research)", "Accept": "application/json"}


def fetch_set_metadata(sets: list[MagicSet], delay: float = 0.1) -> pd.DataFrame:
    rows = []
    for s in sets:
        r = requests.get(API.format(code=s.code.lower()), headers=HEADERS, timeout=30)
        if r.ok:
            d = r.json()
            rows.append({"set": s.code, "scryfall_name": d.get("name"), "release_date": d.get("released_at"),
                         "set_type": d.get("set_type"), "card_count": d.get("card_count")})
        else:
            rows.append({"set": s.code, "scryfall_name": None, "release_date": None,
                         "set_type": None, "card_count": None})
        time.sleep(delay)
    return pd.DataFrame(rows)
