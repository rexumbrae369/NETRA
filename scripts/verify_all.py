"""End-to-end verification: ensure all 10 seeded incidents return SUPPORTED."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from netra.agents.verifier import VerifierAgent
from netra.graph.client import get_graph_client
from netra.paths import epoch_file, incidents_file
from scripts.seed_graph import seed_files


def main() -> int:
    if not incidents_file().is_file() or not epoch_file().is_file():
        print("Seed artifacts missing; generating via seed_files()...")
        seed_files()

    graph = get_graph_client()
    items, total = graph.list_incidents(page=1, limit=50)
    if total == 0:
        print("No incidents found in graph.", file=sys.stderr)
        return 1

    verifier = VerifierAgent(graph)
    failures = 0
    print(f"Verifying {len(items)} incidents against Rust core (backend={graph.backend})...")
    for inc in items:
        res = verifier.verify_incident(inc["id"])
        flag = "OK" if res.status == "SUPPORTED" else "FAIL"
        print(f"  [{flag}] {inc['id']} -> {res.status} (confidence={res.confidence:.4f}, cids={len(res.cids)})")
        if res.status != "SUPPORTED":
            print(f"         reason: {res.reason}")
            failures += 1

    if failures:
        print(f"\nFAILED: {failures}/{len(items)} incidents did not verify.", file=sys.stderr)
        return 1
    print(f"\nALL {len(items)}/{len(items)} incidents returned SUPPORTED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
