"""Ścieżki projektu. Wszystkie ścieżki z konfiguracji są względne wobec katalogu głównego repo."""
from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def resolve(path: str | Path) -> Path:
    """Zamienia ścieżkę z konfiguracji na ścieżkę absolutną względem katalogu repo."""
    p = Path(path)
    return p if p.is_absolute() else REPO_ROOT / p
