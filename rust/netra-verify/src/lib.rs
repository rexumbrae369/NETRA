//! NETRA verification core.
//!
//! A claim is supported only when entity resolution, relation paths, CID
//! recomputation, Merkle inclusion, and the epoch anchor all succeed.
//! Confidence is then decayed along the path. This crate is the only
//! implementation of those checks; Python calls it through the C ABI.

mod anchor;
mod cid;
mod decay;
mod ffi;
mod merkle;

pub use anchor::{parse_root_hex, verify_anchor, write_epoch_file, AnchorClient, AnchorError, EpochRecord, FileAnchorClient};
pub use cid::{leaf_from_cid, recompute_cid, sha256};
pub use decay::propagate_confidence;
pub use merkle::{verify_merkle_proof, MerkleProof, MerkleTree};

#[cfg(all(feature = "onchain", not(target_arch = "wasm32")))]
pub use anchor::EthersAnchorClient;

use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Status {
    Supported,
    Unsupported,
    ProvenanceFail,
    AnchorFail,
}

impl Status {
    pub fn as_str(self) -> &'static str {
        match self {
            Status::Supported => "SUPPORTED",
            Status::Unsupported => "UNSUPPORTED",
            Status::ProvenanceFail => "PROVENANCE_FAIL",
            Status::AnchorFail => "ANCHOR_FAIL",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct VerificationResult {
    pub status: Status,
    pub confidence: f64,
    pub path: Vec<String>,
}

/// Run the cryptographic gates (3–5) after the caller has resolved the graph.
///
/// `resolved_entities` is true when every entity mapped to a node.
/// `relations_connected` is true when every asserted relation has a path.
/// `cid_ok` is true when every source CID recomputed from bytes.
/// `merkle_ok` / `anchor_ok` are the Merkle and anchor gate results.
pub fn judge(
    resolved_entities: bool,
    relations_connected: bool,
    cid_ok: bool,
    merkle_ok: bool,
    anchor_ok: bool,
    c_claim: f64,
    edge_confs: &[f64],
    gamma: f64,
    path: Vec<String>,
) -> VerificationResult {
    let status = if !resolved_entities || !relations_connected {
        Status::Unsupported
    } else if !cid_ok || !merkle_ok {
        Status::ProvenanceFail
    } else if !anchor_ok {
        Status::AnchorFail
    } else {
        Status::Supported
    };
    let confidence = if status == Status::Supported {
        propagate_confidence(c_claim, edge_confs, gamma)
    } else {
        0.0
    };
    VerificationResult {
        status,
        confidence,
        path,
    }
}
