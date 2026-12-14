"""Zestawienie wszystkich uruchomień: konfiguracja -> commit -> metryki.

Użycie:
    python scripts/summarize_runs.py --config config/base.yaml [--out reports/runs_summary.csv]
"""
from __future__ import annotations

import argparse
import json

import pandas as pd
import yaml

from src.config import load_config
from src.paths import resolve


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)

    rows = []
    for run in sorted(resolve(cfg["paths"]["runs"]).iterdir()):
        if not (run / "metrics.json").exists():
            continue
        rc = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8"))
        info = json.loads((run / "run_info.json").read_text(encoding="utf-8"))
        rows.append({"run": run.name, "name": rc["name"], "model": rc["model"]["type"],
                     "subset": rc.get("subset"), "scheme": rc["evaluation"]["scheme"],
                     "commit": (info["git"]["commit"] or "")[:8], "tag": info["git"]["tag"],
                     "dirty": info["git"]["dirty"],
                     **json.loads((run / "metrics.json").read_text(encoding="utf-8"))})
    df = pd.DataFrame(rows)
    print(df.to_string(index=False) if len(df) else "Brak uruchomień.")
    if args.out and len(df):
        df.to_csv(resolve(args.out), index=False)


if __name__ == "__main__":
    main()
