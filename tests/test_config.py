from pathlib import Path

from src.config import load_config
from src.data.sets import ALL_PAIRS, load_sets, normalize_colors, select_subset

ROOT = Path(__file__).resolve().parents[1]


def test_extends_merges_base():
    cfg = load_config(ROOT / "config/experiments/b0_loso.yaml")
    assert cfg["seed"] == 42 and cfg["model"]["type"] == "b0"
    assert cfg["paths"]["processed"] == "data/processed"


def test_override_keeps_other_keys():
    cfg = load_config(ROOT / "config/experiments/b0_temporal.yaml")
    assert cfg["evaluation"]["scheme"] == "temporal"
    assert cfg["evaluation"]["temporal_min_train_sets"] == 10


def test_all_experiment_configs_load():
    for p in (ROOT / "config/experiments").glob("*.yaml"):
        cfg = load_config(p)
        assert {"name", "model", "seed", "paths"} <= cfg.keys(), p.name


def test_sets_file():
    cfg = load_config(ROOT / "config/base.yaml")
    sets = load_sets(cfg)
    codes = [s.code for s in sets]
    assert len(codes) == len(set(codes))  # bez duplikatów; liczba dodatków nie jest zakodowana
    assert len(ALL_PAIRS) == 10
    for s in sets:
        assert len(s.pairs) in (5, 10) and set(s.pairs) <= set(ALL_PAIRS), s.code
    cfg["subset"] = "without_atypical"
    assert {s.code for s in sets} - {s.code for s in select_subset(sets, cfg)} == {"HBG", "SIR", "MH3", "PIO"}


def test_normalize_colors():
    assert normalize_colors("UW") == "WU"
    assert normalize_colors("GW") == "WG"
    assert normalize_colors("RB") == "BR"
