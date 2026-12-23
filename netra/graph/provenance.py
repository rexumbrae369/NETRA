"""Provenance record helpers linking SourceDocuments to EpochAnchors."""

from __future__ import annotations

import json
from typing import Any

from netra.paths import epoch_file


def load_epoch_record(epoch: int = 1) -> dict[str, Any]:
    path = epoch_file() if epoch == 1 else epoch_file().with_name(f"epoch-{epoch}.json")
    if not path.is_file():
        raise FileNotFoundError(f"Epoch anchor file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def find_proof_for_cid(epoch_record: dict[str, Any], cid: str) -> dict[str, Any] | None:
    proofs = epoch_record.get("proofs", {})
    if isinstance(proofs, dict):
        return proofs.get(cid)
    return None
