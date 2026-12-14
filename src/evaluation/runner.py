"""Pętla zewnętrzna eksperymentu: ten sam podział i te same metryki dla każdego modelu."""
from __future__ import annotations

import pandas as pd
from sklearn.base import clone

from src.evaluation.splits import loso_splits, temporal_splits


def run_outer_loop(model, data: dict, cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    """Zwraca prognozy dla każdego dodatku testowego.

    data["sets"]: tabela na dodatek (set, y_set, y_all, release_date, opcjonalnie cechy dodatku)
    data["pairs"]: tabela na parę (set, pair, y_pair, cechy X(s,p)) - potrzebna tylko modelom par
    data["feature_cols"]: lista kolumn cech dla modelu
    """
    sets_df = data["sets"].set_index("set")
    codes = list(sets_df.index)
    ev = cfg["evaluation"]
    if ev["scheme"] == "loso":
        splits = loso_splits(codes)
    elif ev["scheme"] == "temporal":
        splits = temporal_splits(pd.to_datetime(sets_df["release_date"]), ev["temporal_min_train_sets"])
    else:
        raise ValueError(f"Nieznany schemat ewaluacji: {ev['scheme']}")

    feats = data.get("feature_cols", [])
    set_rows, pair_rows = [], []
    for train, test in splits:
        m = clone(model)
        if model.level == "set":
            X_tr = sets_df.loc[train, feats] if feats else sets_df.loc[train, []]
            X_te = sets_df.loc[[test], feats] if feats else sets_df.loc[[test], []]
            m.fit(X_tr, sets_df.loc[train, "y_set"].to_numpy())
            y_hat = float(m.predict(X_te)[0])
        else:
            pairs = data["pairs"]
            tr, te = pairs[pairs["set"].isin(train)], pairs[pairs["set"] == test]
            m.fit(tr[feats], tr["y_pair"])
            te = te.assign(y_pair_pred=m.predict(te[feats]))
            pair_rows.append(te[["set", "pair", "y_pair", "y_pair_pred"]])
            y_hat = float(te["y_pair_pred"].mean())  # nieważona średnia po parach, jak Y(s)
        set_rows.append({"set": test, "n_train_sets": len(train), "y_set": sets_df.loc[test, "y_set"],
                         "y_all": sets_df.loc[test, "y_all"], "y_set_pred": y_hat})
    set_preds = pd.DataFrame(set_rows)
    set_preds["abs_error"] = (set_preds["y_set"] - set_preds["y_set_pred"]).abs()
    pair_preds = pd.concat(pair_rows, ignore_index=True) if pair_rows else None
    return set_preds, pair_preds
