"""Modele. Na razie tylko B0 (src/modeling/baselines.py)."""
from __future__ import annotations

from src.modeling.baselines import HistoricalMean


def build_model(model_cfg: dict, seed: int):
    kind = model_cfg["type"]
    if kind == "b0":
        return HistoricalMean()
    raise ValueError(f"Nieznany typ modelu: {kind}")
