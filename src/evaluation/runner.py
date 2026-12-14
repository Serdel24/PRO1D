"""Pętla zewnętrzna eksperymentu: ten sam podział i te same metryki dla każdego modelu."""
from __future__ import annotations

import pandas as pd
from sklearn.base import clone

from src.evaluation.splits import loso_splits, temporal_splits


def run_outer_loop(model, sets: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Zwraca prognozę Y(s) dla każdego dodatku testowego.

    sets: tabela na dodatek z kolumnami set, y_set, y_all (oraz release_date dla testu czasowego).
    """
    sets_df = sets.set_index("set")
    codes = list(sets_df.index)
    ev = cfg["evaluation"]
    if ev["scheme"] == "loso":
        splits = loso_splits(codes)
    elif ev["scheme"] == "temporal":
        splits = temporal_splits(pd.to_datetime(sets_df["release_date"]), ev["temporal_min_train_sets"])
    else:
        raise ValueError(f"Nieznany schemat ewaluacji: {ev['scheme']}")

    rows = []
    for train, test in splits:
        m = clone(model).fit(sets_df.loc[train, []], sets_df.loc[train, "y_set"].to_numpy())
        y_hat = float(m.predict(sets_df.loc[[test], []])[0])
        rows.append({"set": test, "n_train_sets": len(train), "y_set": sets_df.loc[test, "y_set"],
                     "y_all": sets_df.loc[test, "y_all"], "y_set_pred": y_hat})
    preds = pd.DataFrame(rows)
    preds["abs_error"] = (preds["y_set"] - preds["y_set_pred"]).abs()
    return preds
