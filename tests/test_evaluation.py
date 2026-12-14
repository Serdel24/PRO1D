import numpy as np
import pandas as pd

from src.config import load_config
from src.evaluation.runner import run_outer_loop
from src.evaluation.splits import loso_splits, temporal_splits
from src.modeling import build_model
from src.paths import REPO_ROOT


def test_loso_each_set_once():
    splits = list(loso_splits(["A", "B", "C"]))
    assert [t for _, t in splits] == ["A", "B", "C"]
    assert all(t not in tr for tr, t in splits)


def test_temporal_uses_only_earlier_sets():
    rel = pd.Series(pd.to_datetime(["2021-01-01", "2021-05-01", "2022-01-01", "2023-01-01"]),
                    index=["A", "B", "C", "D"])
    splits = list(temporal_splits(rel, min_train=2))
    assert splits == [(["A", "B"], "C"), (["A", "B", "C"], "D")]


def test_b0_is_leave_one_out_mean():
    y = np.array([8.0, 9.0, 10.0, 9.5])
    sets = pd.DataFrame({"set": list("ABCD"), "y_set": y, "y_all": y + 0.1})
    cfg = {"evaluation": {"scheme": "loso"}}
    preds, _ = run_outer_loop(build_model({"type": "b0"}, seed=0), {"sets": sets}, cfg)
    expected = [(y.sum() - v) / 3 for v in y]
    assert np.allclose(preds["y_set_pred"], expected)


def test_lgbm_is_deterministic():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 5))
    y = X[:, 0] + rng.normal(size=200)
    cfg = load_config(REPO_ROOT / "config/experiments/lgbm_loso.yaml")
    p1 = build_model(cfg["model"], 42).fit(X, y).predict(X)
    p2 = build_model(cfg["model"], 42).fit(X, y).predict(X)
    assert np.array_equal(p1, p2)
