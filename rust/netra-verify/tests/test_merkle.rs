use netra_verify::{sha256, verify_merkle_proof, MerkleTree};

fn leaves() -> Vec<[u8; 32]> {
    ["alpha", "beta", "gamma", "delta", "epsilon"]
        .into_iter()
        .map(|label| sha256(label.as_bytes()))
        .collect()
}

#[test]
fn every_leaf_proves_against_the_root() {
    let tree = MerkleTree::from_leaves(leaves());
    for (index, leaf) in tree.leaves.iter().enumerate() {
        let proof = tree.prove(index).expect("proof");
        assert!(verify_merkle_proof(*leaf, &proof, tree.root));
        assert_eq!(proof.leaf_index, index);
    }
}

#[test]
fn tampered_leaf_fails() {
    let tree = MerkleTree::from_leaves(leaves());
    let proof = tree.prove(2).unwrap();
    let mut leaf = tree.leaves[2];
    leaf[0] ^= 0xff;
    assert!(!verify_merkle_proof(leaf, &proof, tree.root));
}

#[test]
fn tampered_root_fails() {
    let tree = MerkleTree::from_leaves(leaves());
    let proof = tree.prove(0).unwrap();
    let mut root = tree.root;
    root[31] ^= 0x01;
    assert!(!verify_merkle_proof(tree.leaves[0], &proof, root));
}

#[test]
fn single_leaf_root_is_the_leaf() {
    let leaf = sha256(b"only");
    let tree = MerkleTree::from_leaves(vec![leaf]);
    assert_eq!(tree.root, leaf);
    let proof = tree.prove(0).unwrap();
    assert!(proof.siblings.is_empty());
    assert!(verify_merkle_proof(leaf, &proof, tree.root));
}
