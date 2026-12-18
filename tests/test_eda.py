import numpy as np
import pandas as pd

from src.data.audit import audit_file, is_wubrg_ordered
from src.data.eda_stats import dist_stats, variance_decomposition, vif, weighted_slope
from src.features.basic import b1_feature, card_table, pair_stats


def test_dist_stats_matches_expanded_sample():
    vals, w = np.array([7, 9, 8, 12]), np.array([3, 2, 4, 1])
    x = np.repeat(vals, w)
    d = dist_stats(vals, w)
    assert np.isclose(d["mean"], x.mean()) and np.isclose(d["sd"], x.std(ddof=1))
    assert d["median"] == np.median(x) and d["n"] == 10


def test_variance_decomposition_between_sets_only():
    df = pd.DataFrame({"set": list("AABB"), "y_pair": [8.0, 8.0, 10.0, 10.0]})
    vd = variance_decomposition(df)
    assert vd["var_within_set"] == 0 and np.isclose(vd["icc"], 1.0)


def test_vif_detects_collinearity():
    rng = np.random.default_rng(0)
    a = rng.normal(size=200)
    x = pd.DataFrame({"a": a, "b": a + rng.normal(scale=0.05, size=200), "c": rng.normal(size=200)})
    v = vif(x)
    assert v["a"] > 50 and v["c"] < 1.2


def test_weighted_slope():
    assert np.isclose(weighted_slope([1, 2, 3], [2, 4, 6], [1, 5, 1]), 2.0)


def test_wubrg_order():
    assert is_wubrg_ordered("WU") and is_wubrg_ordered("UBG") and not is_wubrg_ordered("UW")
    assert not is_wubrg_ordered("WX")


def test_audit_file(tmp_path):
    df = pd.DataFrame({
        "expansion": "XXX", "event_type": ["PremierDraft"] * 4 + ["TradDraft"],
        "draft_id": ["a", "a", "b", "c", "d"], "build_index": 0, "match_number": [1, 1, 1, 1, 1],
        "game_number": 1, "main_colors": ["WU", "WU", "UW", None, "BR"], "on_play": ["True", "True", "False", "True", "1"],
        "num_turns": [8, 8, -1, 9, 7], "won": [True, True, False, True, False],
        "draft_time": "2024-01-01 10:00:00", "deck_X": 1, "drawn_X": 0,
    })
    path = tmp_path / "g.csv.gz"
    df.to_csv(path, index=False, compression="gzip")
    r = audit_file(path, "XXX", "PremierDraft", chunksize=2)
    c = r["checks"].iloc[0]
    assert c["rows_total"] == 5 and c["rows_event"] == 4
    assert c["duplicate_game_keys"] == 1 and c["duplicate_rows"] == 1
    assert c["main_colors_not_wubrg_order"] == 1 and c["num_turns_le_0"] == 1
    s = r["structure"].iloc[0]
    assert s["n_deck_columns"] == 1 and "TradDraft=1" in s["event_types"]
    cnt = r["counts"]
    # gra z num_turns = -1 nie trafia do rozkładu
    assert cnt[cnt["dim"] == "on_play"]["n"].sum() == 3


def test_card_features():
    cards = [
        {"name": "a", "rarity": "common", "booster": True, "colors": ["W"], "cmc": 2.0,
         "type_line": "Creature — Human", "power": "2", "toughness": "2", "keywords": []},
        {"name": "b", "rarity": "common", "booster": True, "colors": ["U"], "cmc": 3.0,
         "type_line": "Instant", "oracle_text": "Destroy target creature."},
        {"name": "c", "rarity": "common", "booster": True, "colors": ["B"], "cmc": 1.0,
         "type_line": "Creature — Rat", "power": "1", "toughness": "1", "keywords": ["Flying"]},
        {"name": "Plains", "rarity": "common", "booster": True, "colors": [], "cmc": 0.0,
         "type_line": "Basic Land — Plains"},
    ]
    t = card_table(cards, "XXX")
    assert np.isclose(b1_feature(t), 2 / 3)
    ps = pair_stats(t, ["WU"]).iloc[0]
    assert ps["n_commons"] == 2 and ps["creature_share"] == 0.5 and ps["removal_share"] == 0.5


def test_card_features_without_booster_flag():
    cards = [{"name": "a", "rarity": "common", "booster": False, "colors": ["W"], "cmc": 2.0,
              "type_line": "Creature — Human", "power": "2", "toughness": "2"},
             {"name": "b", "rarity": "rare", "booster": False, "colors": ["U"], "cmc": 3.0,
              "type_line": "Instant"}]
    t = card_table(cards, "SIR")
    ps = pair_stats(t, ["WU", "BR"]).set_index("pair")
    assert ps.loc["WU", "n_commons"] == 1 and ps.loc["BR", "n_commons"] == 0
    assert b1_feature(t) == 1.0


def test_tar_gz_old_format(tmp_path):
    import tarfile

    from src.data.io import is_tar_gz, read_header
    from src.data.target import aggregate_games
    csv = tmp_path / "game_data_public.OLD.PremierDraft.csv"
    pd.DataFrame({"expansion": "OLD", "event_type": "PremierDraft", "on_play": [True, False],
                  "num_turns": [8, 9], "won": [True, False], "deck_X": 1}).to_csv(csv, index=False)
    path = tmp_path / "g.csv.gz"
    with tarfile.open(path, "w:gz") as t:
        t.add(csv, arcname=csv.name)
    assert is_tar_gz(path) and read_header(path)[0] == "expansion"
    assert aggregate_games(path, "PremierDraft", ["expansion", "event_type", "main_colors", "num_turns"], 10) is None
    r = audit_file(path, "OLD", "PremierDraft", chunksize=1)
    s = r["structure"].iloc[0]
    assert s["tar_gz"] and not s["has_main_colors"] and r["checks"].iloc[0]["rows_event"] == 2
