"""Inżynieria cech z listy kart (zadanie 6).

Docelowo moduł buduje:
  data/processed/features_pairs.parquet  X(s,p): cechy puli kart pary (krzywa many, stworzenia,
                                          słowa kluczowe, removal, signpost), kolumna `group` w słowniku cech
  data/processed/features_sets.parquet   cechy na poziomie dodatku, m.in. cecha B1
                                          `share_common_creatures_cmc_1_2`
Reguły regex i podział cech na grupy są zamrażane tagiem przed treningiem modeli (dok. 03, sekcja C).
"""
from __future__ import annotations

FEATURE_GROUPS = ["mana_curve", "creatures", "keywords", "removal", "signpost"]


def build_features(cfg: dict):
    raise NotImplementedError("Cechy kart powstaną w zadaniu 6 (scripts/build_features.py).")
