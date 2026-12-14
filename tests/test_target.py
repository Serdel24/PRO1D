import numpy as np
import pandas as pd

from src.data.sets import MagicSet
from src.data.target import aggregate_games, pair_targets, set_targets


def _games(tmp_path):
    df = pd.DataFrame({
        "expansion": "XXX",
        "event_type": ["PremierDraft"] * 6 + ["TradDraft"],
        "main_colors": ["WU", "UW", "WU", "BR", "BR", "WUB", "WU"],
        "num_turns": [8, 10, 9, 7, 9, 12, 30],
        "other_col": 0,
    })
    path = tmp_path / "g.csv.gz"
    df.to_csv(path, index=False, compression="gzip")
    return path


def test_target_definitions(tmp_path):
    sums = aggregate_games(_games(tmp_path), "PremierDraft",
                           ["expansion", "event_type", "main_colors", "num_turns"], chunksize=2)
    s = MagicSet(code="XXX", name="x", year=2026, pairs=("WU", "BR", "WG"))
    pairs, all_games = pair_targets(sums, s, min_games=2)
    p = pairs.set_index("pair")
    assert p.loc["WU", "n_games"] == 3 and p.loc["WU", "y_pair"] == 9.0  # "UW" złączone z "WU"
    assert p.loc["BR", "y_pair"] == 8.0
    assert not p.loc["WG", "included"]  # brak gier -> poniżej progu
    # Y_all: wszystkie gry Premier Draft (także 3 kolory), bez TradDraft
    assert np.isclose(all_games["y_all"], (8 + 10 + 9 + 7 + 9 + 12) / 6)
    st = set_targets(pairs, pd.DataFrame([all_games])).iloc[0]
    assert st["y_set"] == 8.5 and st["n_pairs"] == 2  # nieważona średnia par, nie gier
