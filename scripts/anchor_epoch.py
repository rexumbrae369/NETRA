"""Anchor an evidence epoch Merkle root to EpochAnchor.sol (or local record)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from netra.paths import epoch_file


def main() -> int:
    ep_path = epoch_file()
    if not ep_path.is_file():
        print(f"Epoch file missing at {ep_path}. Run scripts/seed_graph.py first.", file=sys.stderr)
        return 1

    record = json.loads(ep_path.read_text(encoding="utf-8"))
    epoch = int(record["epoch"])
    root_hex = str(record["merkle_root"]).removeprefix("0x")
    bytes32_root = f"0x{root_hex}"

    rpc_url = os.environ.get("ETH_RPC_URL") or os.environ.get("RPC_URL")
    contract = os.environ.get("EPOCH_ANCHOR_ADDRESS")
    private_key = os.environ.get("PRIVATE_KEY")

    if rpc_url and contract and private_key:
        cmd = [
            "cast",
            "send",
            contract,
            "anchor(uint256,bytes32)",
            str(epoch),
            bytes32_root,
            "--rpc-url",
            rpc_url,
            "--private-key",
            private_key,
            "--json",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
        receipt = json.loads(proc.stdout)
        record["chain_tx"] = receipt.get("transactionHash", "")
        block_val = receipt.get("blockNumber", "0")
        record["block_number"] = int(block_val, 16) if isinstance(block_val, str) and block_val.startswith("0x") else int(block_val)
        record["timestamp"] = datetime.now(timezone.utc).isoformat()
        ep_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        print(f"Anchored epoch {epoch} on-chain: tx={record['chain_tx']} block={record['block_number']}")
    else:
        record["anchored_at"] = datetime.now(timezone.utc).isoformat()
        ep_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        print(
            f"Epoch {epoch} root ready for anchoring: {bytes32_root} "
            "(set RPC_URL, EPOCH_ANCHOR_ADDRESS, PRIVATE_KEY to broadcast)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
