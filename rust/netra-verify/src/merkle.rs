//! Binary Merkle tree over 32-byte SHA-256 leaves.
//!
//! Internal nodes are `SHA-256(left || right)`. A lone last node is duplicated.
//! `path_bits` bit *i* (from the leaf upward) is 0 when the current node is the
//! left child and 1 when it is the right child.

use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use subtle::ConstantTimeEq;

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct MerkleProof {
    pub siblings: Vec<[u8; 32]>,
    pub path_bits: u32,
    pub leaf_index: usize,
}

#[derive(Debug, Clone)]
pub struct MerkleTree {
    pub leaves: Vec<[u8; 32]>,
    pub root: [u8; 32],
}

impl MerkleTree {
    pub fn from_leaves(leaves: Vec<[u8; 32]>) -> Self {
        let root = compute_root(&leaves);
        Self { leaves, root }
    }

    pub fn prove(&self, leaf_index: usize) -> Option<MerkleProof> {
        if leaf_index >= self.leaves.len() || self.leaves.is_empty() {
            return None;
        }
        let mut index = leaf_index;
        let mut level = self.leaves.clone();
        let mut siblings = Vec::new();
        let mut path_bits = 0u32;
        let mut bit_pos = 0u32;

        while level.len() > 1 {
            if level.len() % 2 == 1 {
                let last = *level.last().expect("level non-empty");
                level.push(last);
            }
            let is_right = index % 2 == 1;
            let sibling_index = if is_right { index - 1 } else { index + 1 };
            siblings.push(level[sibling_index]);
            if is_right {
                path_bits |= 1 << bit_pos;
            }
            bit_pos += 1;
            let mut next = Vec::with_capacity(level.len() / 2);
            for chunk in level.chunks(2) {
                next.push(hash_pair(&chunk[0], &chunk[1]));
            }
            index /= 2;
            level = next;
        }
        Some(MerkleProof {
            siblings,
            path_bits,
            leaf_index,
        })
    }
}

pub fn verify_merkle_proof(leaf: [u8; 32], proof: &MerkleProof, root: [u8; 32]) -> bool {
    if proof.siblings.len() > 32 {
        return false;
    }
    let mut current = leaf;
    for (i, sibling) in proof.siblings.iter().enumerate() {
        let is_right = ((proof.path_bits >> i) & 1) == 1;
        current = if is_right {
            hash_pair(sibling, &current)
        } else {
            hash_pair(&current, sibling)
        };
    }
    bool::from(current.ct_eq(&root))
}

fn compute_root(leaves: &[[u8; 32]]) -> [u8; 32] {
    if leaves.is_empty() {
        return [0u8; 32];
    }
    let mut level = leaves.to_vec();
    while level.len() > 1 {
        if level.len() % 2 == 1 {
            let last = *level.last().expect("level non-empty");
            level.push(last);
        }
        let mut next = Vec::with_capacity(level.len() / 2);
        for chunk in level.chunks(2) {
            next.push(hash_pair(&chunk[0], &chunk[1]));
        }
        level = next;
    }
    level[0]
}

pub fn hash_pair(left: &[u8; 32], right: &[u8; 32]) -> [u8; 32] {
    let mut hasher = Sha256::new();
    hasher.update(left);
    hasher.update(right);
    hasher.finalize().into()
}
