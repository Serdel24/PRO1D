"""Etap EDA 1: kontrola jakości surowych plików 17Lands (jeden przebieg po każdym pliku).

Wyjście (reports/eda/):
    audit_structure.csv   wiersze, kolumny, typy wydarzeń, zakres draft_time na dodatek
    audit_checks.csv      duplikaty, wartości niepoprawne, kolejność kolorów w main_colors
    audit_missing.csv     braki na kolumnę opisu gry
    audit_counts.csv      rozkład num_turns w przekrojach (para, on_play, rank, dzień draftu, ...)
    audit_turns_vs_draws.csv  próbka: dobrane karty a num_turns (definicja num_turns)

Użycie:
    python scripts/audit_data.py --config config/base.yaml [--sets KHM,LCI]
"""
from __future__ import annotations

import argparse

import pandas as pd

from src.config import load_config
from src.data.audit import audit_file, turns_vs_draws
from src.data.download import game_file_name
from src.data.sets import load_sets
from src.paths import resolve


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--sets", help="tylko te dodatki (kody po przecinku)")
    args = ap.parse_args()
    cfg = load_config(args.config)
    sets = load_sets(cfg)
    if args.sets:
        wanted = set(args.sets.upper().split(","))
        sets = [s for s in sets if s.code in wanted]
    out = resolve(cfg["eda"]["tables"])
    out.mkdir(parents=True, exist_ok=True)

    tables: dict[str, list[pd.DataFrame]] = {}
    for s in sets:
        _, fname = game_file_name(s, cfg)
        path = resolve(cfg["paths"]["raw_17lands"]) / fname
        if not path.exists():
            print(f"{s.code}: brak {fname}, pomijam")
            continue
        event_type = s.event or cfg["target"]["event_type"]
        res = audit_file(path, s.code, event_type, cfg["seventeenlands"]["chunksize"])
        res["turns_vs_draws"] = turns_vs_draws(path, s.code, event_type, cfg["eda"]["draws_sample_rows"])
        for k, v in res.items():
            tables.setdefault(k, []).append(v)
        c = res["checks"].iloc[0]
        if c["rows_event"] == 0:
            print(f"UWAGA {s.code}: żadna gra nie ma event_type = {event_type}; "
                  f"typy w pliku: {res['structure'].iloc[0]['event_types']}")
        print(f"{s.code}: {c['rows_total']} wierszy, {c['rows_event']} z filtrem {event_type}, "
              f"duplikaty kluczy: {c['duplicate_game_keys']}, main_colors poza WUBRG: "
              f"{c['main_colors_not_wubrg_order']}")
    if not tables:
        raise SystemExit("Brak plików do sprawdzenia.")
    for k, v in tables.items():
        pd.concat(v, ignore_index=True).to_csv(out / f"audit_{k}.csv", index=False)
    print(f"Zapisano tabele w {out}")


if __name__ == "__main__":
    main()
