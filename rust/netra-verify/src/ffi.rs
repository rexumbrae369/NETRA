//! C ABI used by the Python VerifierAgent via ctypes.
//! Buffers are caller-allocated. Strings are UTF-8 without a required NUL,
//! except CID output which is NUL-terminated when capacity allows.

use crate::anchor::verify_anchor;
use crate::cid::recompute_cid;
use crate::decay::propagate_confidence;
use crate::merkle::{verify_merkle_proof, MerkleProof};
use std::slice;

fn read_bytes<'a>(ptr: *const u8, len: usize) -> Option<&'a [u8]> {
    if ptr.is_null() && len > 0 {
        return None;
    }
    if len == 0 {
        return Some(&[]);
    }
    Some(unsafe { slice::from_raw_parts(ptr, len) })
}

fn read_hash(ptr: *const u8) -> Option<[u8; 32]> {
    if ptr.is_null() {
        return None;
    }
    let bytes = unsafe { slice::from_raw_parts(ptr, 32) };
    let mut out = [0u8; 32];
    out.copy_from_slice(bytes);
    Some(out)
}

/// Write the CIDv1 of `data` into `out`. Returns the CID length, or -1 on error.
#[no_mangle]
pub extern "C" fn netra_recompute_cid(
    data: *const u8,
    len: usize,
    out: *mut u8,
    out_cap: usize,
) -> i32 {
    let Some(bytes) = read_bytes(data, len) else {
        return -1;
    };
    if out.is_null() {
        return -1;
    }
    let cid = recompute_cid(bytes);
    let raw = cid.as_bytes();
    if out_cap < raw.len() + 1 {
        return -1;
    }
    unsafe {
        std::ptr::copy_nonoverlapping(raw.as_ptr(), out, raw.len());
        *out.add(raw.len()) = 0;
    }
    raw.len() as i32
}

/// Returns 1 when the proof verifies, 0 when it does not, -1 on a bad pointer.
#[no_mangle]
pub extern "C" fn netra_verify_merkle_proof(
    leaf: *const u8,
    siblings: *const u8,
    sibling_count: usize,
    path_bits: u32,
    leaf_index: usize,
    root: *const u8,
) -> i32 {
    let Some(leaf) = read_hash(leaf) else {
        return -1;
    };
    let Some(root) = read_hash(root) else {
        return -1;
    };
    if sibling_count > 0 && siblings.is_null() {
        return -1;
    }
    let mut parsed = Vec::with_capacity(sibling_count);
    for i in 0..sibling_count {
        let ptr = unsafe { siblings.add(i * 32) };
        match read_hash(ptr) {
            Some(hash) => parsed.push(hash),
            None => return -1,
        }
    }
    let proof = MerkleProof {
        siblings: parsed,
        path_bits,
        leaf_index,
    };
    i32::from(verify_merkle_proof(leaf, &proof, root))
}

/// Returns 1 when the roots match in constant time, 0 otherwise, -1 on error.
#[no_mangle]
pub extern "C" fn netra_verify_anchor(root: *const u8, onchain_root: *const u8) -> i32 {
    match (read_hash(root), read_hash(onchain_root)) {
        (Some(root), Some(onchain)) => i32::from(verify_anchor(root, onchain)),
        _ => -1,
    }
}

#[no_mangle]
pub extern "C" fn netra_propagate_confidence(
    c_claim: f64,
    confs: *const f64,
    n: usize,
    gamma: f64,
) -> f64 {
    if n > 0 && confs.is_null() {
        return f64::NAN;
    }
    let edges = if n == 0 {
        &[][..]
    } else {
        unsafe { slice::from_raw_parts(confs, n) }
    };
    propagate_confidence(c_claim, edges, gamma)
}

#[no_mangle]
pub extern "C" fn netra_sha256(data: *const u8, len: usize, out: *mut u8) -> i32 {
    let Some(bytes) = read_bytes(data, len) else {
        return -1;
    };
    if out.is_null() {
        return -1;
    }
    let digest = crate::cid::sha256(bytes);
    unsafe {
        std::ptr::copy_nonoverlapping(digest.as_ptr(), out, 32);
    }
    32
}

#[cfg(feature = "wasm")]
mod wasm_exports {
    use super::*;
    use wasm_bindgen::prelude::*;

    #[wasm_bindgen]
    pub fn wasm_recompute_cid(bytes: &[u8]) -> String {
        recompute_cid(bytes)
    }

    #[wasm_bindgen]
    pub fn wasm_propagate_confidence(c_claim: f64, edge_confs: &[f64], gamma: f64) -> f64 {
        propagate_confidence(c_claim, edge_confs, gamma)
    }

    #[wasm_bindgen]
    pub fn wasm_verify_anchor(root: &[u8], onchain_root: &[u8]) -> bool {
        if root.len() != 32 || onchain_root.len() != 32 {
            return false;
        }
        let mut a = [0u8; 32];
        let mut b = [0u8; 32];
        a.copy_from_slice(root);
        b.copy_from_slice(onchain_root);
        verify_anchor(a, b)
    }
}
