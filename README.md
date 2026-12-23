<p align="center"><img src="assets/banner.svg" alt="NETRA: don't trust the claim, verify it" width="100%"></p>

<p align="center">
  <a href="https://github.com/rexumbrae369/NETRA/archive/refs/heads/main.zip">
    <img src="https://img.shields.io/badge/Download-ZIP-blue?style=for-the-badge&logo=github" alt="Download ZIP">
  </a>
  <a href="https://github.com/rexumbrae369/NETRA/releases/latest">
    <img src="https://img.shields.io/github/v/release/rexumbrae369/NETRA?style=for-the-badge&logo=github" alt="Release">
  </a>
  <a href="https://github.com/rexumbrae369/NETRA/actions">
    <img src="https://img.shields.io/github/actions/workflow/status/rexumbrae369/NETRA/ci.yml?style=for-the-badge" alt="CI">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT%20%2B%20CC--BY--4.0-green?style=for-the-badge" alt="License">
  </a>
</p>

<p align="center"><a href="#why-netra">Why</a> | <a href="#the-journey-of-a-claim">Journey</a> | <a href="#how-a-claim-is-verified">Verification</a> | <a href="#try-the-confidence-math">Confidence</a> | <a href="#statutory-hooks">Law</a> | <a href="#architecture">Architecture</a> | <a href="#quickstart">Quickstart</a> | <a href="#faq">FAQ</a> | <a href="#contribute">Contribute</a></p>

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

## The journey of a claim

```mermaid
sequenceDiagram
    actor R as Reader
    participant V as VerifierAgent
    participant G as Neo4j graph
    participant I as IPFS
    participant E as EpochAnchor.sol
    R->>V: Is this claim supported?
    V->>G: Find entities and paths
    G-->>V: Path and source documents
    V->>I: Fetch each source by CID
    I-->>V: Raw bytes
    V->>V: Recompute CIDv1, walk Merkle proof
    V->>E: Read the epoch root
    E-->>V: 32-byte root
    V-->>R: Verdict with confidence
```

### A walkthrough

Take a **hypothetical** claim: "An automated system wrongly rejected a person's application."

1. NETRA looks for the person, system and organisation as graph entities.
2. It checks that a path links the incident to its evidence.
3. It re-hashes each source document on that path.
4. It checks that each document belongs to an anchored epoch.
5. It lowers the score for every extra hop in the path.

If any of the first four checks fails, the claim is not surfaced as `SUPPORTED`.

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

## How tampering shows up

Each document is a leaf in a binary SHA-256 Merkle tree. Changing one byte changes its hash, every hash above it and therefore the root.

```mermaid
flowchart BT
    A[Doc A] --> AB[Hash AB]
    B[Doc B] --> AB
    C[Doc C] --> CD[Hash CD]
    D[Doc D] --> CD
    AB --> R[Epoch root]
    CD --> R
    R -. compared with .-> E[(EpochAnchor.sol)]
```

To prove Doc A belongs to the epoch, the verifier needs only the hash of Doc B and Hash CD, not the other documents themselves.

| Scenario | Caught by |
|---|---|
| A name in the claim matches nothing in the graph | Gate 1 |
| Two real entities are linked without evidence | Gate 2 |
| A source file is edited after ingestion | Gate 3 |
| A document is added that was never anchored in that epoch | Gate 4 |
| A conclusion rests on a long chain of weak links | Gate 5 lowers its score |

### What the gates cannot catch

- A source that was false when it was first ingested.
- A graph edge that was extracted or labelled wrongly.
- Evidence that was never collected. A missing result does not show that no harm occurred.
- A legal conclusion. `MAY_VIOLATE` flags a possible link for a qualified person to assess.

## Statutory hooks

| Instrument | Why it can matter for AI harm |
|---|---|
| IT Act 2000 | Cyber offences and intermediary liability |
| IT Rules 2021 | Due diligence and grievance handling by intermediaries |
| DPDP Act 2023 | Processing of digital personal data; check which provisions are in force |
| BSA 2023 | Electronic records and expert opinion as evidence |
| Evidence Act §45A | Expert opinion on electronic evidence in legacy matters |
| BNS 2023 / IPC | Offences such as cheating, forgery and defamation |
| RBI guidelines | Regulated lenders and financial services |
| SEBI LODR | Disclosure duties of listed companies |
| Aadhaar Act | Use and protection of identity information |

> [!IMPORTANT]
> This table is orientation, not legal advice. Check the current text and amendments before relying on any provision.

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

## Storage tiers

```mermaid
flowchart LR
    D[Source document] --> H[Hot: IPFS / Pinata]
    D --> W[Warm: Filecoin]
    D --> P[Permanent: Arweave]
    D -- hash only --> A[Merkle tree]
    A -- 32-byte root --> C[(EpochAnchor.sol)]
```

The chain holds only the root, so documents stay off-chain. Publishing to IPFS or Arweave can be hard or impossible to undo, so screen sources for personal data first.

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

**What each local step does**

| Command | Purpose |
|---|---|
| `cp .env.example .env` | Creates your local configuration |
| `cargo build --release --workspace` | Builds the Rust crates |
| `python scripts/seed_graph.py` | Seeds the evidence graph |
| `python scripts/verify_all.py` | Runs verification |
| `uvicorn netra.api.main:app --reload` | Starts the development API |

> [!TIP]
> Keep `.env` out of version control, since it can hold keys for external services.

## Downloads

- **Source ZIP**: https://github.com/rexumbrae369/NETRA/archive/refs/heads/main.zip
- **Latest Release**: https://github.com/rexumbrae369/NETRA/releases/latest
- **IPFS and Arweave**: links to follow once the CID and transaction ID are published.

## FAQ

<details><summary><b>Does SUPPORTED mean the claim is true?</b></summary>

No. It means the evidence path passed the checks. Source quality still needs human judgement.
</details>
<details><summary><b>Why use a blockchain at all?</b></summary>

The anchored root gives a public reference point, so a later change to the evidence set can be detected.
</details>
<details><summary><b>Are documents stored on-chain?</b></summary>

No. `EpochAnchor.sol` holds only a 32-byte root.
</details>
<details><summary><b>Why 0.85?</b></summary>

It is the decay factor (gamma) applied per extra hop, so indirect evidence counts for less. It is a design setting, not a measured probability.
</details>
<details><summary><b>Can I correct or dispute an entry?</b></summary>

Open an issue with the claim and your counter-evidence. Leave sensitive personal data out of public issues.
</details>

## Glossary

| Term | Meaning |
|---|---|
| CID | An identifier derived from a file's content |
| Merkle proof | The sibling hashes linking one leaf to a root |
| Epoch | A batch of evidence anchored under one root |
| Evidence graph | Incidents, sources and laws joined by typed links |
| Falsifiability | A claim is stated so that specific checks can fail it |

## Contribute

NETRA welcomes verified incident extracts, legal-provision mappings, Rust verifier audits, and frontend improvements. See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SECURITY.md](SECURITY.md).

| You can help by | Good first step |
|---|---|
| Adding incidents | Cite a public, checkable source |
| Mapping law | Name the exact provision and its date |
| Auditing the verifier | Try to make a tampered input pass |
| Improving the interface | Make the evidence path easier to read |

<p align="center"><b>Why fear when NETRA is watching!</b></p>
<p align="center"><b>Made with ❤️ and a little bit of Pruthvi's brain 🧠</b></p>
