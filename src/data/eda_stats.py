"""Statystyki do EDA liczone z tabel zagregowanych (zadanie 5)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def dist_stats(values: np.ndarray, weights: np.ndarray) -> dict:
    """Średnia, mediana, odchylenie, skośność, kurtoza (nadwyżkowa) i kwantyle rozkładu
    zapisanego jako wartości z licznościami (np. num_turns -> liczba gier)."""
    v = np.asarray(values, float)
    w = np.asarray(weights, float)
    order = np.argsort(v)
    v, w = v[order], w[order]
    n = w.sum()
    if n == 0:
        return {"n": 0}
    mean = (v * w).sum() / n
    d = v - mean
    var = (w * d ** 2).sum() / (n - 1) if n > 1 else np.nan
    m2 = (w * d ** 2).sum() / n
    m3 = (w * d ** 3).sum() / n
    m4 = (w * d ** 4).sum() / n
    cdf = np.cumsum(w) / n

    def q(p: float) -> float:
        return float(v[np.searchsorted(cdf, p)])

    return {"n": int(n), "mean": mean, "median": q(0.5), "sd": np.sqrt(var), "var": var,
            "skew": m3 / m2 ** 1.5 if m2 > 0 else np.nan,
            "excess_kurtosis": m4 / m2 ** 2 - 3 if m2 > 0 else np.nan,
            "p01": q(0.01), "p25": q(0.25), "p75": q(0.75), "p99": q(0.99),
            "min": float(v[0]), "max": float(v[-1])}


def counts_summary(counts: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """dist_stats dla każdej grupy tabeli counts (kolumny: ..., num_turns, n)."""
    rows = []
    for key, g in counts.groupby(by):
        key = key if isinstance(key, tuple) else (key,)
        rows.append({**dict(zip(by, key)), **dist_stats(g["num_turns"].to_numpy(), g["n"].to_numpy())})
    return pd.DataFrame(rows)


def variance_decomposition(pairs: pd.DataFrame, value: str = "y_pair", group: str = "set") -> dict:
    """Podział wariancji Y(s,p) na część między dodatkami i w obrębie dodatku.
    icc = udział wariancji między dodatkami (jak bardzo pary jednego dodatku są do siebie podobne)."""
    g = pairs.groupby(group)[value]
    within = (pairs[value] - g.transform("mean")).pow(2).sum() / (len(pairs) - g.ngroups)
    k = g.size().mean()
    between_ms = (g.mean() - pairs[value].mean()).pow(2).mul(g.size()).sum() / (g.ngroups - 1)
    between = max((between_ms - within) / k, 0.0)
    return {"var_total": pairs[value].var(), "var_within_set": within, "var_between_set": between,
            "icc": between / (between + within) if between + within > 0 else np.nan}


def vif(x: pd.DataFrame) -> pd.Series:
    """Współczynnik inflacji wariancji: 1 / (1 - R²) regresji każdej cechy na pozostałych."""
    x = x.dropna()
    z = (x - x.mean()) / x.std(ddof=0)
    out = {}
    for c in z:
        others = np.column_stack([np.ones(len(z)), z.drop(columns=c).to_numpy()])
        beta, *_ = np.linalg.lstsq(others, z[c].to_numpy(), rcond=None)
        resid = z[c].to_numpy() - others @ beta
        r2 = 1 - resid.var() / z[c].var(ddof=0)
        out[c] = 1 / (1 - r2) if r2 < 1 else np.inf
    return pd.Series(out, name="vif")


def within_group(df: pd.DataFrame, cols: list[str], group: str = "set") -> pd.DataFrame:
    """Odejmuje średnią dodatku: zostaje zmienność między parami w obrębie dodatku."""
    return df[cols] - df.groupby(group)[cols].transform("mean")


def weighted_slope(x: np.ndarray, y: np.ndarray, w: np.ndarray) -> float:
    x, y, w = (np.asarray(a, float) for a in (x, y, w))
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    return float((w * (x - mx) * (y - my)).sum() / (w * (x - mx) ** 2).sum())
