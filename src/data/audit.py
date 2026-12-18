"""Kontrola jakości surowych plików gier 17Lands (zadanie 5, EDA).

Jeden przebieg po pliku, porcjami, tylko po kolumnach opisu gry (bez kolumn kart). Wynik to małe
tabele, z których skrypt EDA liczy statystyki i wykresy bez ponownego czytania surowych plików:

- `structure`: liczba wierszy i kolumn, kolumny kart według prefiksu, zakres `draft_time`;
- `missing`: liczba braków na kolumnę opisu gry;
- `checks`: duplikaty, wartości niepoprawne, kolejność kolorów w `main_colors`;
- `counts`: liczba gier dla (wymiar, wartość, `num_turns`), np. (on_play, True, 9);
- `turns_vs_draws`: próbka gier z liczbą dobranych kart, do sprawdzenia definicji `num_turns`.

Tabela `counts` zawiera pełny rozkład `num_turns` w każdym przekroju, więc średnie, mediany,
wariancje i skośność da się z niej policzyć dokładnie.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.io import read_game_csv, read_header, is_tar_gz
from src.data.sets import WUBRG

# Kolumny opisu gry w plikach 17Lands; czytane są tylko te, które są w nagłówku pliku.
GAME_COLUMNS = [
    "expansion", "event_type", "draft_id", "draft_time", "game_time", "build_index", "match_number",
    "game_number", "rank", "opp_rank", "main_colors", "splash_colors", "on_play", "num_mulligans",
    "opp_num_mulligans", "opp_colors", "num_turns", "won", "user_n_games_bucket",
    "user_game_win_rate_bucket",
]
CARD_PREFIXES = ["deck_", "sideboard_", "drawn_", "tutored_", "opening_hand_"]
# Klucz gry: jedna gra jednego użytkownika (draft, wersja talii, mecz, gra w meczu).
GAME_KEY = ["draft_id", "build_index", "match_number", "game_number"]
# Przekroje, w których zapisywany jest rozkład num_turns.
COUNT_DIMS = ["main_colors", "on_play", "won", "rank", "num_mulligans", "user_game_win_rate_bucket",
              "user_n_games_bucket", "draft_date", "has_splash", "game_number"]


def _bool(series: pd.Series) -> pd.Series:
    """'True'/'False'/1/0 -> 'True'/'False'; inne wartości bez zmian (żeby dało się je policzyć)."""
    s = series.astype("string").str.strip()
    return s.replace({"1": "True", "0": "False", "true": "True", "false": "False",
                      "1.0": "True", "0.0": "False"})


def is_wubrg_ordered(colors: str) -> bool:
    if any(c not in WUBRG for c in colors):
        return False
    idx = [WUBRG.index(c) for c in colors]
    return idx == sorted(idx)


def audit_file(path: Path, set_code: str, event_type: str, chunksize: int) -> dict[str, pd.DataFrame]:
    header = read_header(path)
    cols = [c for c in GAME_COLUMNS if c in header]
    key = [c for c in GAME_KEY if c in cols]

    n_rows = 0
    n_kept = 0
    missing = Counter()
    event_counts = Counter()
    counts = defaultdict(int)          # (dim, value, num_turns) -> n
    invalid = Counter()
    color_strings = Counter()
    key_hashes, row_hashes = [], []
    tmin, tmax = None, None

    reader = read_game_csv(path, usecols=cols, chunksize=chunksize, dtype="string")
    for chunk in reader:
        n_rows += len(chunk)
        missing.update(chunk.isna().sum().to_dict())
        event_counts.update(chunk["event_type"].fillna("<NA>").value_counts().to_dict())
        if key:
            key_hashes.append(pd.util.hash_pandas_object(chunk[key], index=False).to_numpy())
        row_hashes.append(pd.util.hash_pandas_object(chunk, index=False).to_numpy())

        ch = chunk[chunk["event_type"] == event_type].copy()
        n_kept += len(ch)
        turns = pd.to_numeric(ch["num_turns"], errors="coerce")
        invalid["num_turns_not_numeric"] += int((turns.isna() & ch["num_turns"].notna()).sum())
        invalid["num_turns_missing"] += int(ch["num_turns"].isna().sum())
        invalid["num_turns_le_0"] += int((turns <= 0).sum())
        invalid["num_turns_not_integer"] += int(((turns % 1) != 0).sum())
        for b in ["on_play", "won"]:
            if b in ch:
                ch[b] = _bool(ch[b])
                invalid[f"{b}_not_bool"] += int((~ch[b].isin(["True", "False"]) & ch[b].notna()).sum())
        if "main_colors" in ch:
            color_strings.update(ch["main_colors"].fillna("").value_counts().to_dict())
        if "splash_colors" in ch:
            ch["has_splash"] = ch["splash_colors"].fillna("").str.len().gt(0).map({True: "True", False: "False"})
        if "draft_time" in ch:
            dt = pd.to_datetime(ch["draft_time"], errors="coerce")
            invalid["draft_time_unparseable"] += int((dt.isna() & ch["draft_time"].notna()).sum())
            ch["draft_date"] = dt.dt.strftime("%Y-%m-%d")
            if dt.notna().any():
                lo, hi = dt.min(), dt.max()
                tmin = lo if tmin is None or lo < tmin else tmin
                tmax = hi if tmax is None or hi > tmax else tmax

        ok = turns.notna() & (turns > 0)
        ch = ch[ok]
        ch["num_turns"] = turns[ok].round().astype(int)
        for dim in COUNT_DIMS:
            if dim not in ch:
                continue
            g = ch.groupby([ch[dim].fillna("<NA>"), "num_turns"]).size()
            for (val, t), n in g.items():
                counts[(dim, str(val), int(t))] += int(n)

    def n_dup(arrs: list[np.ndarray]) -> int:
        if not arrs:
            return 0
        a = np.concatenate(arrs)
        return int(len(a) - len(np.unique(a)))

    non_wubrg = {c: n for c, n in color_strings.items() if c and not is_wubrg_ordered(c)}
    checks = {
        "set": set_code, "rows_total": n_rows, "rows_event": n_kept,
        "duplicate_game_keys": n_dup(key_hashes) if key else np.nan,
        "duplicate_rows": n_dup(row_hashes),
        "main_colors_empty": int(color_strings.get("", 0)),
        "main_colors_distinct": len([c for c in color_strings if c]),
        "main_colors_not_wubrg_order": int(sum(non_wubrg.values())),
        "main_colors_not_wubrg_examples": ";".join(sorted(non_wubrg)[:10]),
        **{k: int(v) for k, v in invalid.items()},
    }
    structure = {
        "set": set_code, "file": path.name, "event_filter": event_type,
        "tar_gz": is_tar_gz(path), "has_main_colors": "main_colors" in header,
        "n_columns": len(header), "n_game_columns": len(cols),
        **{f"n_{p.rstrip('_')}_columns": sum(h.startswith(p) for h in header) for p in CARD_PREFIXES},
        "draft_time_min": None if tmin is None else str(tmin),
        "draft_time_max": None if tmax is None else str(tmax),
        "event_types": ";".join(f"{k}={v}" for k, v in sorted(event_counts.items())),
        "missing_game_columns": ";".join(c for c in GAME_COLUMNS if c not in header),
    }
    return {
        "structure": pd.DataFrame([structure]),
        "checks": pd.DataFrame([checks]),
        "missing": pd.DataFrame([{"set": set_code, "column": c, "n_missing": int(missing.get(c, 0)),
                                  "share_missing": missing.get(c, 0) / n_rows if n_rows else np.nan}
                                 for c in cols]),
        "counts": pd.DataFrame([{"set": set_code, "dim": d, "value": v, "num_turns": t, "n": n}
                                for (d, v, t), n in counts.items()]),
    }


def turns_vs_draws(path: Path, set_code: str, event_type: str, nrows: int) -> pd.DataFrame:
    """Na próbce pierwszych `nrows` wierszy: liczba dobranych kart w trakcie gry (`drawn_*`)
    i kart w ręce startowej (`opening_hand_*`) w zależności od `num_turns` i `on_play`.

    Jeśli `num_turns` liczy tury jednego gracza, liczba dobranych kart rośnie o ok. 1 na turę;
    jeśli liczy tury obu graczy łącznie, o ok. 0,5. Ręka startowa pokazuje, jaka część kart
    jest w ogóle śledzona w kolumnach kart (np. czy są w nich podstawowe lądy)."""
    header = read_header(path)
    drawn = [c for c in header if c.startswith("drawn_")]
    hand = [c for c in header if c.startswith("opening_hand_")]
    base = [c for c in ["event_type", "on_play", "num_turns", "num_mulligans"] if c in header]
    if not drawn or "num_turns" not in base:
        return pd.DataFrame()
    df = read_game_csv(path, usecols=base + drawn + hand, nrows=nrows, low_memory=False)
    df = df[df["event_type"].astype(str) == event_type]
    out = pd.DataFrame({
        "on_play": _bool(df["on_play"]) if "on_play" in df else "<NA>",
        "num_turns": pd.to_numeric(df["num_turns"], errors="coerce"),
        "num_mulligans": pd.to_numeric(df.get("num_mulligans", 0), errors="coerce"),
        "drawn": df[drawn].sum(axis=1),
        "opening_hand": df[hand].sum(axis=1) if hand else np.nan,
    }).dropna(subset=["num_turns"])
    g = out.groupby(["on_play", "num_turns"]).agg(
        n=("drawn", "size"), drawn_mean=("drawn", "mean"), opening_hand_mean=("opening_hand", "mean"),
        mulligans_mean=("num_mulligans", "mean")).reset_index()
    g.insert(0, "set", set_code)
    return g
