# Contributing to NETRA

Thank you for helping build verification-first AI-harm accountability for India.

## Principles

1. **Evidence first.** Every incident must carry a canonical extract, statutory citation, and reproducible CIDv1.
2. **One cryptographic source of truth.** Never re-implement CID, Merkle, anchor, or confidence-decay logic in Python or TypeScript — call `rust/netra-verify`.
3. **No unverified claims.** Run `python scripts/verify_all.py` before opening a PR touching data, storage, graph, or verifier logic.

## Development Workflow

```bash
cargo test --workspace
python scripts/seed_graph.py
pytest
python scripts/verify_all.py
```

## Pull Requests

- Keep changes focused and well tested.
- Update relevant tests and docs in the same PR.
- Ensure CI checks pass for Rust, Python, and Web.
