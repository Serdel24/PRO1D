"""Etap 3: uruchomienie eksperymentu opisanego plikiem konfiguracyjnym.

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


def load_data(cfg: dict) -> pd.DataFrame:
    proc = resolve(cfg["paths"]["processed"])
    codes = [s.code for s in select_subset(load_sets(cfg), cfg)]
    sets = pd.read_csv(proc / "targets_sets.csv")
    meta_path = proc / "sets.csv"
    if meta_path.exists():
        sets = sets.merge(pd.read_csv(meta_path)[["set", "release_date"]], on="set", how="left")
    return sets[sets["set"].isin(codes)].reset_index(drop=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    cfg = load_config(ap.parse_args().config)

    set_seed(cfg["seed"])
    sets = load_data(cfg)
    model = build_model(cfg["model"], cfg["seed"])
    run_dir = start_run(cfg)

    preds = run_outer_loop(model, sets, cfg)
    preds.to_csv(run_dir / "predictions_sets.csv", index=False)
    metrics = summarize(preds)
    save_metrics(run_dir, metrics)
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    print(f"Wyniki: {run_dir}")


if __name__ == "__main__":
    main()
