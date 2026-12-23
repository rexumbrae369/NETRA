<p align="center"><img src="assets/banner.svg" alt="NETRA: don't trust the claim, verify it" width="100%"></p>

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-blue?style=for-the-badge&logo=github)](https://github.com/rexumbrae369/NETRA/archive/refs/heads/main.zip)
[![Release](https://img.shields.io/github/v/release/rexumbrae369/NETRA?style=for-the-badge&logo=github)](https://github.com/rexumbrae369/NETRA/releases/latest)
[![CI](https://img.shields.io/github/actions/workflow/status/rexumbrae369/NETRA/ci.yml?style=for-the-badge)](https://github.com/rexumbrae369/NETRA/actions)
[![License](https://img.shields.io/badge/License-MIT%20%2B%20CC--BY--4.0-green?style=for-the-badge)](LICENSE)

<p align="center"><a href="#why-netra">Why</a> | <a href="#how-a-claim-is-verified">Verification</a> | <a href="#try-the-confidence-math">Confidence</a> | <a href="#architecture">Architecture</a> | <a href="#quickstart">Quickstart</a> | <a href="#contribute">Contribute</a></p>

NETRA is a verification-first AI-harm accountability observatory for India that tracks AI harms, statutory hooks (IT Act 2000, IT Rules 2021, DPDP Act 2023, Evidence Act §45A / BSA 2023, RBI guidelines, SEBI LODR, Aadhaar Act, BNS / IPC), regulatory advisories, and enforcement gaps. Its wedge is the **Verifier Agent** — a five-gate falsifiability oracle backed by a single-source-of-truth Rust cryptographic core (`netra-verify`). No claim is surfaced as `SUPPORTED` unless every entity resolves, every relation connects, every source document's recomputed CIDv1 matches, its Merkle proof verifies against an anchored 32-byte root in `EpochAnchor.sol`, and confidence decays along the evidence path.

## Why NETRA

An allegation about AI harm is easy to repeat and hard to check. NETRA ties each claim to entities, graph paths, source documents and an on-chain anchor, so a reader can trace where it came from.

| You want to know | NETRA tracks |
|---|---|
| What happened? | AI-harm incidents and their evidence |
| Which law may apply? | Statutory hooks, linked as `MAY_VIOLATE` |
| What did regulators say? | Regulatory advisories |
| What is still missing? | Enforcement gaps |

> [!NOTE]
> `SUPPORTED` means the evidence passed NETRA's checks. It is not a legal finding, and it does not prove a source is truthful.

## How a claim is verified

<p align="center"><img src="assets/gates.svg" alt="Animation of the five verification gates" width="100%"></p>

```mermaid
flowchart TD
    C([Claim]) --> G1{1. Entities resolve?}
    G1 -->|yes| G2{2. Relations connect?}
    G2 -->|yes| G3{3. CIDv1 matches?}
    G3 -->|yes| G4{4. Merkle root anchored?}
    G4 -->|yes| G5[5. Apply confidence decay]
    G5 --> S([SUPPORTED])
    G1 & G2 & G3 & G4 -->|no| N([Not SUPPORTED])
```

Open a gate to see what it checks.

<details><summary><b>Gate 1: Entities</b></summary>

Every entity in the claim maps to a node in the Neo4j graph.
</details>
<details><summary><b>Gate 2: Relations</b></summary>

Every asserted relation has a connecting graph path, such as `Incident -> EVIDENCED_BY`.
</details>
<details><summary><b>Gate 3: Content</b></summary>

Every `SourceDocument` on the path resolves to an IPFS CID. Its recomputed SHA-256 / CIDv1 (raw, base32) must match, so altered bytes fail.
</details>
<details><summary><b>Gate 4: Anchor</b></summary>

The CID leaf's Merkle proof must produce the root stored in `EpochAnchor.sol` for that epoch. Only the 32-byte root goes on-chain.
</details>
<details><summary><b>Gate 5: Confidence decay</b></summary>

Longer evidence paths score lower:

$$C_{\text{path}} = C_{\text{claim}} \times \prod C_{\text{edge}} \times 0.85^{(\text{path\_len} - 1)}$$
</details>

## Try the confidence math

Illustrative numbers: claim confidence 0.90, two edges at 0.95 and 0.90, path length 2.

| Step | Value |
|---|---|
| Claim | 0.900 |
| After edge 1 (× 0.95) | 0.855 |
| After edge 2 (× 0.90) | 0.770 |
| After decay (× 0.85) | **0.654** |

<details><summary>How fast does decay alone reduce a score?</summary>

| Path length | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Multiplier | 1.000 | 0.850 | 0.723 | 0.614 | 0.522 |
</details>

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

<details><summary><b>Components at a glance</b></summary>

| Part | Role |
|---|---|
| `web/` | Next.js 15 and Cytoscape.js interface |
| `netra/api` | FastAPI with Pydantic v2 |
| `netra/billing` | Stripe Meters |
| `mojo/` | Mojo classifier |
| `netra-verify` | Rust core with C ABI and WASM feature |
| Neo4j 5 + GDS | Evidence graph, FastRP and KNN |
| `EpochAnchor.sol` | Stores epoch roots |
| IPFS, Filecoin, Arweave | Hot, warm and permanent storage |
</details>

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
- **IPFS and Arweave**: links to follow once the CID and transaction ID are published.

## Contribute

NETRA welcomes verified incident extracts, legal-provision mappings, Rust verifier audits, and frontend improvements. See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SECURITY.md](SECURITY.md).
