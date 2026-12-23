"""Repository paths. NETRA_ROOT overrides autodetection."""

from __future__ import annotations

import os
from pathlib import Path


def repo_root() -> Path:
    override = os.environ.get("NETRA_ROOT")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[1]


def data_dir() -> Path:
    return repo_root() / "data"


def ipfs_store() -> Path:
    path = data_dir() / "ipfs_store"
    path.mkdir(parents=True, exist_ok=True)
    return path


def epoch_file() -> Path:
    return data_dir() / "epochs" / "epoch-1.json"


def incidents_file() -> Path:
    return data_dir() / "seeds" / "sample_incidents.json"


def ledger_file() -> Path:
    path = data_dir() / "ledger"
    path.mkdir(parents=True, exist_ok=True)
    return path / "usage.jsonl"
