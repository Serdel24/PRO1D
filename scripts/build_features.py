"""Etap 3: cechy kart X(s,p) i cechy dodatku (zadanie 6, jeszcze niezaimplementowane).

Użycie:
    python scripts/build_features.py --config config/base.yaml
"""
from __future__ import annotations

import argparse

from src.config import load_config
from src.features import build_features


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", required=True)
    build_features(load_config(ap.parse_args().config))


if __name__ == "__main__":
    main()
