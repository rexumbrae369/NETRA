"""Evidence storage backends: hot (IPFS), warm (Filecoin), permanent (Arweave)."""

from netra.storage.arweave import fetch as fetch_arweave, store_permanent
from netra.storage.filecoin import make_deal
from netra.storage.ipfs import cid_for_bytes, fetch, pin_bytes

__all__ = [
    "cid_for_bytes",
    "fetch",
    "fetch_arweave",
    "make_deal",
    "pin_bytes",
    "store_permanent",
]
