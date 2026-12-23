//! CIDv1 (raw, sha2-256, base32) content identifiers.
//!
//! Layout: multibase('b') || base32( 0x01 || 0x55 || 0x12 || 0x20 || sha256(bytes) )

use sha2::{Digest, Sha256};

const BASE32_ALPHABET: &[u8; 32] = b"abcdefghijklmnopqrstuvwxyz234567";

/// Recompute the canonical CIDv1 for raw bytes.
pub fn recompute_cid(bytes: &[u8]) -> String {
    let digest = Sha256::digest(bytes);
    let mut multihash = Vec::with_capacity(34);
    multihash.push(0x12);
    multihash.push(0x20);
    multihash.extend_from_slice(&digest);

    let mut cid = Vec::with_capacity(36);
    cid.push(0x01); // CIDv1
    cid.push(0x55); // multicodec raw
    cid.extend_from_slice(&multihash);
    format!("b{}", base32_nopad(&cid))
}

/// SHA-256 of the CID string. This is the Merkle leaf for a source document.
pub fn leaf_from_cid(cid: &str) -> [u8; 32] {
    Sha256::digest(cid.as_bytes()).into()
}

pub fn sha256(bytes: &[u8]) -> [u8; 32] {
    Sha256::digest(bytes).into()
}

fn base32_nopad(data: &[u8]) -> String {
    let mut out = String::new();
    let mut buffer: u64 = 0;
    let mut bits: u32 = 0;
    for byte in data {
        buffer = (buffer << 8) | u64::from(*byte);
        bits += 8;
        while bits >= 5 {
            bits -= 5;
            let index = ((buffer >> bits) & 0x1f) as usize;
            out.push(BASE32_ALPHABET[index] as char);
        }
    }
    if bits > 0 {
        let index = ((buffer << (5 - bits)) & 0x1f) as usize;
        out.push(BASE32_ALPHABET[index] as char);
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn empty_payload_matches_canonical_cid() {
        // Well-known CIDv1 raw SHA-256 of the empty byte string.
        assert_eq!(
            recompute_cid(b""),
            "bafkreihdwdcefgh4dqkjv67uzcmw7ojee6xedzdetojuzjevtenxquvyku"
        );
    }

    #[test]
    fn hello_world_cid() {
        assert_eq!(
            recompute_cid(b"hello world"),
            "bafkreifzjut3te2nhyekklss27nh3k72ysco7y32koao5eei66wof36n5e"
        );
    }
}
