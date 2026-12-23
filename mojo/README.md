# NETRA Mojo Modules

`classifier.mojo` scores Indian AI-harm incident text against the **OWASP LLM Top 10** (`LLM01`–`LLM10`) and **MITRE ATLAS** (`AML.Txxxx`) taxonomies.
`confidence.mojo` mirrors the confidence-decay formula from `rust/netra-verify/src/decay.rs`.

> Note: On Windows, the Rust verifier core (`rust/netra-verify`) remains the single source of truth for cryptographic verification (CID, Merkle, anchor, decay). Mojo runs natively on Linux/macOS (or inside WSL2 Ubuntu-24.04).

## Usage

```bash
mojo run mojo/classifier.mojo
mojo test mojo/classifier.mojo
```
