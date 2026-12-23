# NETRA — National Evidence, Trends & Reasoning Atlas

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-blue?style=for-the-badge&logo=github)](https://github.com/rexumbrae369/NETRA/archive/refs/heads/main.zip)
[![Release](https://img.shields.io/github/v/release/rexumbrae369/NETRA?style=for-the-badge&logo=github)](https://github.com/rexumbrae369/NETRA/releases/latest)
[![IPFS](https://img.shields.io/badge/IPFS-Pinned-65C2CB?style=for-the-badge&logo=ipfs)](https://ipfs.io/ipfs/REPLACE_WITH_CID)
[![Arweave](https://img.shields.io/badge/Arweave-Permanent-222222?style=for-the-badge)](https://arweave.net/REPLACE_WITH_TX)
[![CI](https://img.shields.io/github/actions/workflow/status/rexumbrae369/NETRA/ci.yml?style=for-the-badge)](https://github.com/rexumbrae369/NETRA/actions)
[![License](https://img.shields.io/badge/License-MIT%20%2B%20CC--BY--4.0-green?style=for-the-badge)](LICENSE)

NETRA is a verification-first AI-harm accountability observatory for India that tracks AI harms, statutory hooks (IT Act 2000, IT Rules 2021, DPDP Act 2023, Evidence Act §45A / BSA 2023, RBI guidelines, SEBI LODR, Aadhaar Act, IPC), regulatory advisories, and enforcement gaps. Its wedge is the **Verifier Agent** — a five-gate falsifiability oracle backed by a single-source-of-truth Rust cryptographic core (`netra-verify`). No claim is surfaced as `SUPPORTED` unless every entity resolves, every relation connects, every source document's recomputed CIDv1 matches, its Merkle proof verifies against an anchored 32-byte root in `EpochAnchor.sol`, and confidence decays along the evidence path.

## Architecture

```
+-------------------------------------------------------------------+
|  Next.js 15 + Cytoscape.js (web/)   |   FastMCP Server (5 tools)  |
+-------------------------------------+-----------------------------+
                                      |
                        FastAPI + Pydantic v2 (netra/api)
                        Stripe Meters (netra/billing)
                        Mojo 1.0 Classifier (mojo/)
                                      |
              +-----------------------+-----------------------+
              |                                               |
  VerifierAgent (ctypes / CLI)                  Neo4j 5 + GDS (FastRP/KNN)
              |                                               |
  +-----------------------------------+        +------------------------------+
  | Layer 3: Rust Core (netra-verify) |        |  Evidence Graph              |
  |  • CIDv1 (raw, sha2-256, base32)  |        |  • Incident -> EVIDENCED_BY  |
  |  • Binary SHA-256 Merkle proofs   |        |  • Incident -> MAY_VIOLATE   |
  |  • Constant-time anchor check     |        |  • EpochAnchor -> ANCHORS    |
  |  • Confidence decay (gamma=0.85)  |        +------------------------------+
  |  • C ABI (FFI) + WASM feature     |
  +-----------------------------------+
              |
  +-------------------------------------------------------------------+
  | Layer 2: EpochAnchor.sol (Solidity ^0.8.20 — 32-byte root only)   |
  | Layer 1: Hot (IPFS/Pinata) | Warm (Filecoin) | Permanent (Arweave)|
  +-------------------------------------------------------------------+
```

## Five-Gate Verification Algorithm

A claim is `SUPPORTED` **iff**:

1. Every entity maps to a node in the Neo4j graph.
2. Every asserted relation has a connecting graph path.
3. Every `SourceDocument` on that path resolves to an IPFS CID whose recomputed SHA-256 / CIDv1 matches.
4. The CID leaf is in a Merkle proof whose root matches the on-chain `EpochAnchor` for that epoch.
5. Path confidence decays strictly as:

$$C_{\text{path}} = C_{\text{claim}} \times \prod C_{\text{edge}} \times 0.85^{(\text{path\_len} - 1)}$$

## Quickstart

```bash
cp .env.example .env
docker compose up -d
```

Or run locally:

```bash
cargo build --release --workspace
python scripts/seed_graph.py
python scripts/verify_all.py
uvicorn netra.api.main:app --reload
```

## Downloads

- **Source ZIP**: https://github.com/rexumbrae369/NETRA/archive/refs/heads/main.zip
- **Latest Release**: https://github.com/rexumbrae369/NETRA/releases/latest
- **IPFS**: https://ipfs.io/ipfs/REPLACE_WITH_CID
- **Arweave**: https://arweave.net/REPLACE_WITH_TX

## Contribute

NETRA welcomes verified incident extracts, legal-provision mappings, Rust verifier audits, and frontend improvements. See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SECURITY.md](SECURITY.md).
