"""Wczytywanie konfiguracji YAML z dziedziczeniem (`extends`)."""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import yaml


def _deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _deep_merge(out[key], value)
        else:
            out[key] = copy.deepcopy(value)
    return out


def load_config(path: str | Path) -> dict[str, Any]:
    """Wczytuje plik YAML. Klucz `extends` wskazuje plik bazowy (ścieżka względem bieżącego pliku);
    wartości z bieżącego pliku nadpisują bazowe, słowniki są łączone rekurencyjnie."""
    path = Path(path).resolve()
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    parent = cfg.pop("extends", None)
    if parent is not None:
        cfg = _deep_merge(load_config(path.parent / parent), cfg)
    cfg.setdefault("_source", str(path))
    return cfg


def save_config(cfg: dict, path: str | Path) -> None:
    """Zapisuje pełną (rozwiniętą) konfigurację uruchomienia."""
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, allow_unicode=True, sort_keys=False)
