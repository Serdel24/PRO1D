"""Model docelowy: LightGBM (zalążek, pełna wersja w zadaniu 8).

Determinizm: `deterministic=True` + `force_row_wise=True` + stała liczba wątków + `random_state`
z konfiguracji. Przy tych ustawieniach ponowne uruchomienie na tym samym sprzęcie i wersji
biblioteki daje identyczny model (dokumentacja LightGBM, parametr `deterministic`).
"""
from __future__ import annotations


def make_lgbm(params: dict, seed: int):
    from lightgbm import LGBMRegressor

    params = {k: v for k, v in params.items() if k != "tuning"}
    params.setdefault("deterministic", True)
    params.setdefault("force_row_wise", True)
    params.setdefault("n_jobs", 1)
    model = LGBMRegressor(random_state=seed, **params)
    model.level = "pair"
    return model
