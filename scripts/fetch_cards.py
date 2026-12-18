"""Etap EDA 2: karty dodatków ze Scryfall i wstępne cechy puli par (tylko do EDA).

Wyjście:
    data/raw/scryfall/cards_<SET>.json   surowe obiekty kart (poza Gitem)
    data/processed/cards.csv             tabela kart
    reports/eda/card_pair_stats.csv      wstępne cechy uproszczonej puli każdej pary
    reports/eda/card_set_stats.csv       cecha B1 na dodatek

Użycie:
    python scripts/fetch_cards.py --config config/base.yaml [--offline]
"""
from __future__ import annotations

import argparse
import json

import pandas as pd

from src.config import load_config
from src.data.sets import load_sets
from src.features.basic import b1_feature, card_table, pair_stats
from src.paths import resolve


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--offline", action="store_true", help="użyj tylko zapisanych plików JSON")
    args = ap.parse_args()
    cfg = load_config(args.config)
    raw = resolve(cfg["paths"]["raw_scryfall"])
    raw.mkdir(parents=True, exist_ok=True)

    tables, pstats, sstats = [], [], []
    for s in load_sets(cfg):
        path = raw / f"cards_{s.code}.json"
        if not path.exists():
            if args.offline:
                print(f"{s.code}: brak {path.name}, pomijam")
                continue
            from src.data.scryfall import fetch_set_cards
            path.write_text(json.dumps(fetch_set_cards(s.code)), encoding="utf-8")
        cards = json.loads(path.read_text(encoding="utf-8"))
        if not cards:
            print(f"{s.code}: Scryfall nie zwrócił kart")
            continue
        t = card_table(cards, s.code)
        tables.append(t)
        pstats.append(pair_stats(t, list(s.pairs)))
        sstats.append({"set": s.code, "n_cards": len(t), "n_booster": int(t["booster"].sum()),
                       "booster_flag_missing": not t["booster"].any(),
                       "n_booster_commons": int((t["booster"] & (t["rarity"] == "common")).sum()),
                       "b1_cheap_common_creatures": b1_feature(t)})
        print(f"{s.code}: {len(t)} kart, {int(t['booster'].sum())} z boosterów")
    resolve(cfg["paths"]["processed"]).mkdir(parents=True, exist_ok=True)
    pd.concat(tables).to_csv(resolve(cfg["paths"]["processed"]) / "cards.csv", index=False)
    out = resolve(cfg["eda"]["tables"])
    out.mkdir(parents=True, exist_ok=True)
    pd.concat(pstats).to_csv(out / "card_pair_stats.csv", index=False)
    pd.DataFrame(sstats).to_csv(out / "card_set_stats.csv", index=False)
    print(f"Zapisano tabele w {out}")


if __name__ == "__main__":
    main()
