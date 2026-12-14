"""Etap 1: pobranie plików gier 17Lands dla dodatków z config/sets.yaml.

Użycie:
    python scripts/download_data.py --config config/base.yaml [--sets KHM STX] [--force] [--verify]
"""
from __future__ import annotations

import argparse

from src.config import load_config
from src.data.download import download_game_data, read_manifest, verify_manifest, write_manifest
from src.data.sets import load_sets
from src.paths import resolve


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--sets", nargs="*", help="kody dodatków (domyślnie wszystkie)")
    ap.add_argument("--force", action="store_true", help="pobierz ponownie istniejące pliki")
    ap.add_argument("--verify", action="store_true", help="tylko sprawdź sumy kontrolne z manifestu")
    args = ap.parse_args()
    cfg = load_config(args.config)

    if args.verify:
        problems = verify_manifest(cfg)
        print("\n".join(problems) if problems else "Wszystkie pliki zgodne z manifestem.")
        raise SystemExit(1 if problems else 0)

    sets = [s for s in load_sets(cfg) if not args.sets or s.code in args.sets]
    manifest_path = resolve(cfg["paths"]["manifest"])
    manifest = read_manifest(manifest_path)
    for s in sets:
        try:
            row = download_game_data(s, cfg, force=args.force)
        except Exception as e:  # jeden brakujący plik nie przerywa pobierania pozostałych
            print(f"{s.code}: BŁĄD {e}")
            continue
        manifest[row["file"]] = row
        write_manifest(manifest_path, manifest)
        print(f"{s.code}: {row['file']} ({int(row['size_bytes']) / 1e6:.1f} MB, {row['downloaded_at']})")


if __name__ == "__main__":
    main()
