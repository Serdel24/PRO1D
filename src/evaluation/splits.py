"""Podziały po dodatkach (dok. 03, sekcja E)."""
from __future__ import annotations

from collections.abc import Iterator

import pandas as pd


def loso_splits(sets: list[str]) -> Iterator[tuple[list[str], str]]:
    """Leave-one-set-out: każdy dodatek raz testowy, pozostałe treningowe."""
    for test in sets:
        yield [s for s in sets if s != test], test


def temporal_splits(release: pd.Series, min_train: int) -> Iterator[tuple[list[str], str]]:
    """Rolling origin: dodatki w kolejności daty premiery; dodatek testowy, przed którym wyszło
    co najmniej `min_train` dodatków, jest prognozowany modelem uczonym tylko na wcześniejszych.
    `release`: indeks = kod dodatku, wartości = data premiery."""
    if release.isna().any():
        missing = ", ".join(release[release.isna()].index)
        raise ValueError(f"Brak daty premiery dla: {missing} (uzupełnij release_date w config/sets.yaml)")
    order = release.sort_values(kind="stable")
    codes = list(order.index)
    for i, test in enumerate(codes):
        earlier = [c for c in codes[:i] if order[c] < order[test]]
        if len(earlier) >= min_train:
            yield earlier, test
