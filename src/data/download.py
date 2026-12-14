"""Pobieranie plików 17Lands z zapisem daty pobrania i sumy kontrolnej (manifest)."""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
from pathlib import Path

import requests

from src.data.sets import MagicSet
from src.paths import resolve

MANIFEST_FIELDS = ["set", "event", "file", "url", "downloaded_at", "size_bytes", "sha256"]


def sha256sum(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def game_file_name(s: MagicSet, cfg: dict) -> tuple[str, str]:
    event = s.event or cfg["seventeenlands"]["default_event"]
    return event, f"game_data_public.{s.code}.{event}.csv.gz"


def read_manifest(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {row["file"]: row for row in csv.DictReader(f)}


def write_manifest(path: Path, rows: dict[str, dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MANIFEST_FIELDS)
        w.writeheader()
        for key in sorted(rows):
            w.writerow(rows[key])


def download_game_data(s: MagicSet, cfg: dict, force: bool = False) -> dict:
    """Pobiera plik gier dla dodatku i zwraca wiersz manifestu.
    Jeśli plik już istnieje, nie pobiera go ponownie (chyba że force=True)."""
    event, fname = game_file_name(s, cfg)
    url = cfg["seventeenlands"]["url_template"].format(set=s.code, event=event)
    out = resolve(cfg["paths"]["raw_17lands"]) / fname
    out.parent.mkdir(parents=True, exist_ok=True)
    manifest = read_manifest(resolve(cfg["paths"]["manifest"]))
    if out.exists() and not force and fname in manifest:
        return manifest[fname]
    tmp = out.with_suffix(out.suffix + ".part")
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for block in r.iter_content(chunk_size=1 << 20):
                f.write(block)
    tmp.replace(out)
    return {
        "set": s.code, "event": event, "file": fname, "url": url,
        "downloaded_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "size_bytes": out.stat().st_size, "sha256": sha256sum(out),
    }


def verify_manifest(cfg: dict) -> list[str]:
    """Porównuje pliki w data/raw z sumami z manifestu. Zwraca listę niezgodności."""
    problems = []
    raw_dir = resolve(cfg["paths"]["raw_17lands"])
    for fname, row in read_manifest(resolve(cfg["paths"]["manifest"])).items():
        path = raw_dir / fname
        if not path.exists():
            problems.append(f"brak pliku: {fname}")
        elif sha256sum(path) != row["sha256"]:
            problems.append(f"inna suma kontrolna: {fname}")
    return problems
