"""Zmienna celu z danych 17Lands.

Y(s,p): średnia `num_turns` z gier Premier Draft, w których `main_colors` = p (splash nie wyklucza gry);
        pary z liczbą gier poniżej progu są pomijane.
Y(s):   nieważona średnia Y(s,p) po parach dodatku (cel prognozy, dok. 01 sekcja B).
Y_all(s): średnia `num_turns` ze wszystkich gier dodatku, tylko sanity check (dok. 03 sekcja E).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.data.io import read_game_csv, read_header
from src.data.sets import MagicSet, normalize_colors


def aggregate_games(path: Path, event_type: str, columns: list[str], chunksize: int) -> pd.DataFrame | None:
    """Czyta plik gier porcjami (tylko potrzebne kolumny) i zwraca sumy na `main_colors`:
    liczba gier, suma i suma kwadratów `num_turns`. Dzięki temu plik o setkach tysięcy wierszy
    i ~1500 kolumnach nie musi się mieścić w pamięci.
    Zwraca None, jeśli w pliku brakuje którejś z kolumn (np. `main_colors` w starszym formacie)."""
    if missing := [c for c in columns if c not in read_header(path)]:
        print(f"{path.name}: brak kolumn {missing}")
        return None
    parts = []
    reader = read_game_csv(path, usecols=columns, chunksize=chunksize,
                         dtype={"main_colors": "string", "event_type": "string"})
    for chunk in reader:
        chunk = chunk[chunk["event_type"] == event_type].dropna(subset=["main_colors", "num_turns"])
        t = chunk["num_turns"].astype(float)
        parts.append(pd.DataFrame({"main_colors": chunk["main_colors"], "n": 1.0, "s": t, "s2": t * t})
                     .groupby("main_colors").sum())
    if not parts:
        return pd.DataFrame(columns=["n", "s", "s2"])
    return pd.concat(parts).groupby(level=0).sum()


def pair_targets(sums: pd.DataFrame, s: MagicSet, min_games: int) -> tuple[pd.DataFrame, dict]:
    """Z sum na `main_colors` liczy Y(s,p) dla par z P(s) oraz Y_all(s) ze wszystkich gier."""
    total_n = sums["n"].sum()
    y_all = float(sums["s"].sum() / total_n) if total_n else np.nan
    by_pair = sums.copy()
    by_pair.index = [normalize_colors(c) for c in by_pair.index]
    by_pair = by_pair.groupby(level=0).sum()
    rows = []
    for p in s.pairs:
        if p in by_pair.index:
            n, sm, s2 = by_pair.loc[p, ["n", "s", "s2"]]
        else:
            n, sm, s2 = 0.0, 0.0, 0.0
        mean = sm / n if n else np.nan
        var = (s2 - n * mean * mean) / (n - 1) if n > 1 else np.nan
        rows.append({"set": s.code, "pair": p, "n_games": int(n), "y_pair": mean,
                     "se_pair": float(np.sqrt(var / n)) if n > 1 else np.nan,
                     "included": bool(n >= min_games)})
    pairs = pd.DataFrame(rows)
    return pairs, {"set": s.code, "n_games_all": int(total_n), "y_all": y_all}


def set_targets(pairs: pd.DataFrame, all_games: pd.DataFrame) -> pd.DataFrame:
    """Y(s) jako nieważona średnia Y(s,p) po parach, które przeszły próg liczby gier."""
    inc = pairs[pairs["included"]]
    out = inc.groupby("set").agg(y_set=("y_pair", "mean"), n_pairs=("pair", "size"),
                                 n_games_pairs=("n_games", "sum")).reset_index()
    out = out.merge(all_games, on="set", how="left")
    out["y_all_minus_y_set"] = out["y_all"] - out["y_set"]
    return out
