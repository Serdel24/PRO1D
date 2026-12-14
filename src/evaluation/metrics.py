"""Metryki (dok. 03, sekcja E). Wszystkie w turach."""
from __future__ import annotations

import numpy as np
import pandas as pd


def mae(y_true, y_pred) -> float:
    return float(np.mean(np.abs(np.asarray(y_true) - np.asarray(y_pred))))


def rmse(y_true, y_pred) -> float:
    return float(np.sqrt(np.mean((np.asarray(y_true) - np.asarray(y_pred)) ** 2)))


def summarize(preds: pd.DataFrame) -> dict:
    """preds: kolumny set, y_set, y_set_pred, y_all."""
    return {
        "n_sets": int(len(preds)),
        "format_mae": mae(preds["y_set"], preds["y_set_pred"]),
        "format_rmse": rmse(preds["y_set"], preds["y_set_pred"]),
        "mae_vs_y_all": mae(preds["y_all"], preds["y_set_pred"]),  # analiza wrażliwości
    }
