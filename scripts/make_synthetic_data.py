"""Syntetyczne pliki gier w formacie 17Lands do sprawdzenia potoku bez pobierania danych.

Tworzy małe pliki game_data_public.<SET>.PremierDraft.csv.gz w data/synthetic/raw/ dla kilku
dodatków z config/sets.yaml. Wynik NIE jest danymi do pracy; służy tylko testowi dymnemu
(config/experiments/smoke_synthetic.yaml).

Użycie:
    python scripts/make_synthetic_data.py --config config/experiments/smoke_synthetic.yaml
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.config import load_config
from src.data.download import game_file_name
from src.data.sets import load_sets
from src.paths import resolve
from src.utils.seed import set_seed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--games-per-pair", type=int, default=1500)
    args = ap.parse_args()
    cfg = load_config(args.config)
    rng = set_seed(cfg["seed"])
    out_dir = resolve(cfg["paths"]["raw_17lands"])
    out_dir.mkdir(parents=True, exist_ok=True)

    for s in load_sets(cfg)[: cfg.get("synthetic_n_sets", 12)]:
        set_tempo = rng.normal(9.0, 0.4)
        frames = []
        for p in s.pairs:
            n = int(args.games_per_pair * rng.uniform(0.5, 1.5))
            frames.append(pd.DataFrame({
                "expansion": s.code, "event_type": "PremierDraft", "main_colors": p,
                "num_turns": rng.poisson(set_tempo + rng.normal(0, 0.3), n).clip(3, 25)}))
        frames.append(pd.DataFrame({"expansion": s.code, "event_type": "TradDraft", "main_colors": "WU",
                                    "num_turns": rng.poisson(12, 200)}))  # ma zostać odfiltrowane
        _, fname = game_file_name(s, cfg)
        pd.concat(frames).to_csv(out_dir / fname, index=False, compression="gzip")
        print(f"{s.code}: {fname}")


if __name__ == "__main__":
    main()
