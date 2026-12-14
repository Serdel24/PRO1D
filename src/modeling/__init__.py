"""Modele: B0, B1 (src/modeling/baselines.py) i LightGBM (src/modeling/lgbm.py).

Każdy model ma atrybut `level`:
  "set"  - uczy się i prognozuje od razu tempo formatu Y(s) (B0, B1),
  "pair" - prognozuje Y(s,p), a Y(s) to nieważona średnia prognoz par (elastic net, LightGBM).
"""
from __future__ import annotations

from src.modeling.baselines import HistoricalMean, OneFeatureLinear


def build_model(model_cfg: dict, seed: int):
    kind = model_cfg["type"]
    params = dict(model_cfg.get("params") or {})
    if kind == "b0":
        return HistoricalMean()
    if kind == "b1":
        return OneFeatureLinear(feature=params["feature"])
    if kind == "lgbm":
        from src.modeling.lgbm import make_lgbm
        return make_lgbm(params, seed)
    raise ValueError(f"Nieznany typ modelu: {kind}")
