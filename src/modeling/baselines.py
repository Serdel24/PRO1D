"""Modele bazowe na poziomie formatu (dok. 03, sekcja D)."""
from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin


class HistoricalMean(RegressorMixin, BaseEstimator):
    """B0: średnia Y(s) dodatków treningowych. Ignoruje cechy dodatku testowego."""

    def fit(self, X, y):
        self.mean_ = float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(len(X), self.mean_)
