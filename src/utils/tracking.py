"""Zapis uruchomień eksperymentów: reports/runs/<data>_<nazwa>/.

Każdy katalog uruchomienia zawiera:
  config.yaml       pełna konfiguracja (po rozwinięciu `extends`)
  run_info.json     commit, stan repozytorium, wersje bibliotek, sprzęt, czas
  predictions.csv   prognozy dla każdego dodatku testowego
  metrics.json      metryki zbiorcze
"""
from __future__ import annotations

import datetime as dt
import json
import platform
import subprocess
from importlib import metadata
from pathlib import Path

from src.config import save_config
from src.paths import REPO_ROOT, resolve

TRACKED_PACKAGES = ["numpy", "pandas", "scikit-learn", "lightgbm", "scipy", "pyyaml", "pyarrow"]


def _git(*args: str) -> str | None:
    try:
        return subprocess.check_output(["git", *args], cwd=REPO_ROOT, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def git_state() -> dict:
    # zmiany (także nowe pliki) w kodzie i konfiguracji; dokumenty nie wpływają na wynik
    status = _git("status", "--porcelain", "--", "src", "scripts", "config", "requirements.txt")
    return {
        "commit": _git("rev-parse", "HEAD"),
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "tag": _git("describe", "--tags", "--exact-match"),
        "dirty": bool(status) if status is not None else None,
    }


def environment_info() -> dict:
    versions = {}
    for pkg in TRACKED_PACKAGES:
        try:
            versions[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            versions[pkg] = None
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "packages": versions,
    }


def start_run(cfg: dict, now: dt.datetime | None = None) -> Path:
    """Tworzy katalog uruchomienia i zapisuje konfigurację oraz informacje o stanie kodu."""
    now = now or dt.datetime.now()
    base = resolve(cfg["paths"]["runs"])
    run_dir = base / f"{now:%Y-%m-%d_%H%M%S}_{cfg['name']}"
    run_dir.mkdir(parents=True, exist_ok=False)
    save_config(cfg, run_dir / "config.yaml")
    info = {"started": now.isoformat(timespec="seconds"), "git": git_state(), "env": environment_info()}
    (run_dir / "run_info.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    if info["git"]["dirty"]:
        print("UWAGA: repozytorium ma niezacommitowane zmiany; wynik nie będzie w pełni odtwarzalny.")
    return run_dir


def save_metrics(run_dir: Path, metrics: dict) -> None:
    (run_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
