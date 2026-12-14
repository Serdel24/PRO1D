"""Etap 4: uruchomienie eksperymentu opisanego plikiem konfiguracyjnym.

Uczy model w pętli zewnętrznej (leave-one-set-out albo test czasowy), zapisuje prognozy
i metryki w reports/runs/<data>_<nazwa>/ razem z kopią konfiguracji i hashem commita.

Użycie:
    python scripts/run_experiment.py --config config/experiments/b0_loso.yaml
"""
from __future__ import annotations

import argparse
import json

import pandas as pd

from src.config import load_config
from src.data.sets import load_sets, select_subset
from src.evaluation.metrics import summarize
from src.evaluation.runner import run_outer_loop
from src.modeling import build_model
from src.paths import resolve
from src.utils.seed import set_seed
from src.utils.tracking import save_metrics, start_run


def load_data(cfg: dict) -> dict:
    proc = resolve(cfg["paths"]["processed"])
    codes = [s.code for s in select_subset(load_sets(cfg), cfg)]
    sets = pd.read_csv(proc / "targets_sets.csv")
    meta_path = proc / "sets.csv"
    if meta_path.exists():
        sets = sets.merge(pd.read_csv(meta_path)[["set", "release_date"]], on="set", how="left")
    sets = sets[sets["set"].isin(codes)].reset_index(drop=True)
    data = {"sets": sets, "feature_cols": []}

    if cfg.get("features") == "sets":
        f = pd.read_parquet(proc / "features_sets.parquet")
        data["sets"] = sets.merge(f, on="set", how="left")
        data["feature_cols"] = [cfg["model"]["params"]["feature"]]
    elif cfg.get("features") == "pairs":
        pairs = pd.read_csv(proc / "targets_pairs.csv")
        pairs = pairs[pairs["included"] & pairs["set"].isin(data["sets"]["set"])]
        f = pd.read_parquet(proc / "features_pairs.parquet")
        data["pairs"] = pairs.merge(f, on=["set", "pair"], how="inner")
        data["feature_cols"] = [c for c in f.columns if c not in ("set", "pair")]
    return data


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    cfg = load_config(ap.parse_args().config)

    set_seed(cfg["seed"])
    data = load_data(cfg)
    model = build_model(cfg["model"], cfg["seed"])
    run_dir = start_run(cfg)

    set_preds, pair_preds = run_outer_loop(model, data, cfg)
    set_preds.to_csv(run_dir / "predictions_sets.csv", index=False)
    if pair_preds is not None:
        pair_preds.to_csv(run_dir / "predictions_pairs.csv", index=False)
    metrics = summarize(set_preds, pair_preds)
    save_metrics(run_dir, metrics)
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    print(f"Wyniki: {run_dir}")


if __name__ == "__main__":
    main()
