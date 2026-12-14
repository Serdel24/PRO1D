"""Modele bazowe na poziomie formatu (dok. 03, sekcja D)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.linear_model import LinearRegression


class HistoricalMean(RegressorMixin, BaseEstimator):
    """B0: średnia Y(s) dodatków treningowych. Ignoruje cechy dodatku testowego."""

    level = "set"

    def fit(self, X, y):
        self.mean_ = float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(len(X), self.mean_)


class OneFeatureLinear(RegressorMixin, BaseEstimator):
    """B1: regresja liniowa Y(s) na jednej cesze wybranej z góry
    (udział commonowych stworzeń o koszcie 1–2 wśród commonów)."""

    level = "set"

    def __init__(self, feature: str = "share_common_creatures_cmc_1_2"):
        self.feature = feature

    def fit(self, X: pd.DataFrame, y):
        self.model_ = LinearRegression().fit(X[[self.feature]], y)
        return self

    def predict(self, X: pd.DataFrame):
        return self.model_.predict(X[[self.feature]])
