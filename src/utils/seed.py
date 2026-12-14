"""Jedno miejsce ustawiania ziarna losowości."""
from __future__ import annotations

import os
import random

import numpy as np


def set_seed(seed: int) -> np.random.Generator:
    """Ustawia ziarno dla `random`, NumPy i haszowania Pythona.

    LightGBM dostaje ziarno osobno, jako parametr `random_state` modelu (patrz src/modeling).
    Zwraca generator NumPy, który należy przekazywać jawnie tam, gdzie potrzebna jest losowość.
    """
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    return np.random.default_rng(seed)
