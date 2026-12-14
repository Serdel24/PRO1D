"""Lista dodatków i par kolorów (config/sets.yaml)."""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations

import yaml

from src.paths import resolve

WUBRG = "WUBRG"
ALL_PAIRS = ["".join(p) for p in combinations(WUBRG, 2)]  # WU, WB, WR, WG, UB, ...


def normalize_colors(colors: str) -> str:
    """Sortuje litery kolorów w kolejności WUBRG, np. 'UW' -> 'WU', 'GW' -> 'WG'."""
    # TODO (zad. 5, przy ładowaniu danych): sprawdzić na prawdziwych plikach 17Lands, czy `main_colors`
    # ma zawsze kolejność WUBRG. Jeśli tak, normalizacja jest zbędna, ale nieszkodliwa.
    return "".join(sorted(colors, key=WUBRG.index))


@dataclass(frozen=True)
class MagicSet:
    code: str
    name: str
    year: int
    pairs: tuple[str, ...]
    flags: frozenset[str] = field(default_factory=frozenset)
    event: str | None = None
    release_date: str | None = None  # ręczne nadpisanie daty ze Scryfall


def load_sets(cfg: dict) -> list[MagicSet]:
    with open(resolve(cfg["paths"]["sets_file"]), encoding="utf-8") as f:
        raw = yaml.safe_load(f)["sets"]
    sets = []
    for s in raw:
        pairs = ALL_PAIRS if s["pairs"] == "all10" else [normalize_colors(p) for p in s["pairs"]]
        sets.append(MagicSet(code=s["code"], name=s["name"], year=int(s["year"]), pairs=tuple(pairs),
                             flags=frozenset(s.get("flags", [])), event=s.get("event"),
                             release_date=s.get("release_date")))
    return sets


def select_subset(sets: list[MagicSet], cfg: dict) -> list[MagicSet]:
    """Zwraca podzbiór dodatków wskazany w konfiguracji eksperymentu (klucz `subset`)."""
    name = cfg.get("subset", "all")
    rule = cfg["subsets"][name]
    if rule is None:
        return list(sets)
    if "exclude_flag" in rule:
        return [s for s in sets if rule["exclude_flag"] not in s.flags]
    if "require_flag" in rule:
        return [s for s in sets if rule["require_flag"] in s.flags]
    raise ValueError(f"Nieznana reguła podzbioru: {rule}")
