"""Metryki (dok. 03, sekcja E). Wszystkie w turach."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


def mae(y_true, y_pred) -> float:
    return float(np.mean(np.abs(np.asarray(y_true) - np.asarray(y_pred))))


def rmse(y_true, y_pred) -> float:
    return float(np.sqrt(np.mean((np.asarray(y_true) - np.asarray(y_pred)) ** 2)))


def mean_within_set_spearman(pairs: pd.DataFrame) -> float:
    """Korelacja Spearmana Ŷ(s,p) i Y(s,p) w obrębie dodatku, uśredniona po dodatkach."""
    vals = []
    for _, g in pairs.groupby("set"):
        if len(g) >= 3:
            vals.append(spearmanr(g["y_pair"], g["y_pair_pred"]).statistic)
    return float(np.nanmean(vals)) if vals else float("nan")


def summarize(set_preds: pd.DataFrame, pair_preds: pd.DataFrame | None = None) -> dict:
    """set_preds: kolumny set, y_set, y_set_pred, y_all. pair_preds (opcjonalnie): set, pair, y_pair, y_pair_pred."""
    out = {
        "n_sets": int(len(set_preds)),
        "format_mae": mae(set_preds["y_set"], set_preds["y_set_pred"]),
        "format_rmse": rmse(set_preds["y_set"], set_preds["y_set_pred"]),
        "mae_vs_y_all": mae(set_preds["y_all"], set_preds["y_set_pred"]),  # analiza wrażliwości
    }
    if pair_preds is not None:
        out["pair_mae"] = mae(pair_preds["y_pair"], pair_preds["y_pair_pred"])
        out["within_set_spearman"] = mean_within_set_spearman(pair_preds)
    return out
