"""Etap 2: zmienna celu z plików 17Lands i metadane dodatków.

Wyjście (data/processed/):
    targets_pairs.csv  Y(s,p), liczba gier, błąd standardowy, czy para przeszła próg
    targets_sets.csv   Y(s), Y_all(s), liczba par i gier
    sets.csv           metadane dodatków z datą premiery (Scryfall lub release_date z config/sets.yaml)

Użycie:
    python scripts/prepare_data.py --config config/base.yaml [--skip-scryfall]
"""
from __future__ import annotations

import argparse

import pandas as pd

from src.config import load_config
from src.data.download import game_file_name
from src.data.sets import load_sets
from src.data.target import aggregate_games, pair_targets, set_targets
from src.paths import resolve


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--skip-scryfall", action="store_true", help="nie pobieraj dat premier ze Scryfall")
    args = ap.parse_args()
    cfg = load_config(args.config)
    sets = load_sets(cfg)
    out_dir = resolve(cfg["paths"]["processed"])
    out_dir.mkdir(parents=True, exist_ok=True)
    tl, tg = cfg["seventeenlands"], cfg["target"]

    pair_tables, all_rows = [], []
    for s in sets:
        _, fname = game_file_name(s, cfg)
        path = resolve(cfg["paths"]["raw_17lands"]) / fname
        if not path.exists():
            print(f"{s.code}: brak {fname}, pomijam (uruchom scripts/download_data.py)")
            continue
        event_type = s.event or tg["event_type"]
        sums = aggregate_games(path, event_type, tl["columns"], tl["chunksize"])
        if sums is None:
            print(f"{s.code}: pomijam (inny format pliku, zob. reports/eda/audit_structure.csv)")
            continue
        pairs, all_games = pair_targets(sums, s, tg["min_games_per_pair"])
        pair_tables.append(pairs)
        all_rows.append(all_games)
        print(f"{s.code}: {int(pairs['included'].sum())}/{len(pairs)} par powyżej progu, "
              f"{all_games['n_games_all']} gier")

    if not pair_tables:
        raise SystemExit("Brak danych do przetworzenia.")
    pairs = pd.concat(pair_tables, ignore_index=True)
    pairs.to_csv(out_dir / "targets_pairs.csv", index=False)
    set_targets(pairs, pd.DataFrame(all_rows)).to_csv(out_dir / "targets_sets.csv", index=False)

    meta = pd.DataFrame([{"set": s.code, "name": s.name, "year": s.year, "flags": ";".join(sorted(s.flags)),
                          "release_date": s.release_date} for s in sets])
    if not args.skip_scryfall:
        from src.data.scryfall import fetch_set_metadata
        sf = fetch_set_metadata(sets).rename(columns={"release_date": "release_date_scryfall"})
        meta = meta.merge(sf, on="set", how="left")
        meta["release_date"] = meta["release_date"].fillna(meta["release_date_scryfall"])
    meta.to_csv(out_dir / "sets.csv", index=False)
    print(f"Zapisano tabele w {out_dir}")


if __name__ == "__main__":
    main()
