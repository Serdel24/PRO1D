"""Czytanie plików gier 17Lands.

Część starszych plików `*.csv.gz` to w rzeczywistości archiwum tar spakowane gzipem (w środku jeden
plik CSV). Funkcje poniżej rozpoznają to po nagłówku tar i przekazują pandas właściwą kompresję.
"""
from __future__ import annotations

import gzip
from pathlib import Path

import pandas as pd


def is_tar_gz(path: Path) -> bool:
    with gzip.open(path, "rb") as f:
        head = f.read(512)
    return len(head) >= 262 and head[257:262] == b"ustar"


def compression_for(path: Path):
    return {"method": "tar", "mode": "r:gz"} if is_tar_gz(path) else "infer"


def read_game_csv(path: Path, **kwargs):
    """pd.read_csv z kompresją dobraną do pliku (gzip albo tar.gz)."""
    return pd.read_csv(path, compression=compression_for(path), **kwargs)


def read_header(path: Path) -> list[str]:
    return list(read_game_csv(path, nrows=0).columns)
