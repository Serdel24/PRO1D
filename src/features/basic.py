"""Wstępne cechy kart do EDA (zadanie 5).

Uproszczona pula pary kolorów: karty common z boosterów dodatku, bez lądów, których kolory są
podzbiorem pary (karty bezbarwne wchodzą do każdej puli). Bez wag częstości w boosterze i bez
dodatkowych arkuszy; pełną definicję puli i cech ustala zadanie 6. Te cechy służą tylko do
sprawdzenia, czy proste własności kart w ogóle wiążą się z Y, i do oceny współliniowości.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

# Przybliżenie removalu po tekście zasad (tylko do EDA; reguły do modelu powstają w zadaniu 6).
REMOVAL_RE = re.compile(
    r"(destroy|exile) target (creature|nonland permanent|permanent)"
    r"|deals? \d+ damage to (any target|target creature|target attacking|target blocking)"
    r"|target creature (gets|an opponent controls gets) -\d+/-\d+"
    r"|fights? (target|another target|up to one target)",
    re.IGNORECASE)


def _face(card: dict, key: str):
    if key in card:
        return card[key]
    faces = card.get("card_faces") or []
    return faces[0].get(key) if faces and key in faces[0] else None


def _colors(card: dict) -> str:
    cols = card.get("colors")
    if cols is None:
        cols = sorted({c for f in card.get("card_faces", []) for c in f.get("colors", [])})
    return "".join(c for c in "WUBRG" if c in cols)


def _num(x) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan  # np. '*' albo brak


def card_table(cards: list[dict], set_code: str) -> pd.DataFrame:
    rows = []
    for c in cards:
        type_line = _face(c, "type_line") or ""
        text = " ".join(filter(None, [c.get("oracle_text")] +
                                [f.get("oracle_text") for f in c.get("card_faces", [])]))
        rows.append({
            "set": set_code, "name": c.get("name"), "rarity": c.get("rarity"), "booster": bool(c.get("booster")),
            "colors": _colors(c), "cmc": _num(c.get("cmc")), "type_line": type_line,
            "is_land": "Land" in type_line.split("—")[0], "is_basic": "Basic" in type_line.split("—")[0], "is_creature": "Creature" in type_line.split("—")[0],
            "power": _num(_face(c, "power")), "toughness": _num(_face(c, "toughness")),
            "keywords": ";".join(c.get("keywords", [])), "removal_proxy": bool(REMOVAL_RE.search(text)),
        })
    return pd.DataFrame(rows)


def _pool_stats(pool: pd.DataFrame) -> dict:
    cr = pool[pool["is_creature"]]
    n = len(pool)
    return {
        "n_commons": n,
        "creature_share": len(cr) / n if n else np.nan,
        "cheap_creature_share": (cr["cmc"] <= 2).sum() / n if n else np.nan,
        "mean_cmc": pool["cmc"].mean(),
        "mean_power": cr["power"].mean(),
        "mean_toughness": cr["toughness"].mean(),
        "flying_share": pool["keywords"].str.contains("Flying").mean(),
        "removal_share": pool["removal_proxy"].mean(),
    }


def in_boosters(cards: pd.DataFrame) -> pd.Series:
    """Karty z boosterów. Dodatki tylko na Arenę (np. SIR) mogą nie mieć w Scryfall żadnej karty
    z `booster` = true; wtedy brane są wszystkie karty dodatku."""
    return cards["booster"] if cards["booster"].any() else pd.Series(True, index=cards.index)


def pair_stats(cards: pd.DataFrame, pairs: list[str]) -> pd.DataFrame:
    """Statystyki uproszczonej puli dla każdej pary (common, z boosterów, bez lądów)."""
    base = cards[in_boosters(cards) & (cards["rarity"] == "common") & ~cards["is_land"]]
    rows = []
    for p in pairs:
        mask = np.array([set(cs) <= set(p) for cs in base["colors"]], dtype=bool)
        pool = base.loc[mask]
        rows.append({"set": cards["set"].iloc[0], "pair": p, **_pool_stats(pool)})
    return pd.DataFrame(rows)


def b1_feature(cards: pd.DataFrame) -> float:
    """Cecha B1: udział commonowych stworzeń o koszcie 1–2 wśród wszystkich commonów
    (bez podstawowych lądów, które nie są kartami dodatku w sensie draftu)."""
    com = cards[in_boosters(cards) & (cards["rarity"] == "common") & ~cards["is_basic"]]
    if com.empty:
        return np.nan
    return float((com["is_creature"] & com["cmc"].between(1, 2)).sum() / len(com))
