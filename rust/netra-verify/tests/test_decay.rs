use netra_verify::{propagate_confidence, verify_anchor};

#[test]
fn formula_matches_the_spec() {
    let value = propagate_confidence(0.9, &[0.8, 0.5, 1.0], 0.85);
    let expected = 0.9 * 0.8 * 0.5 * 1.0 * 0.85_f64.powi(2);
    assert!((value - expected).abs() < 1e-12);
}

#[test]
fn gamma_is_one_when_a_single_edge_is_present() {
    let value = propagate_confidence(0.5, &[0.25], 0.85);
    assert!((value - 0.125).abs() < 1e-12);
}

#[test]
fn anchor_equality_is_exact() {
    let root = [7u8; 32];
    assert!(verify_anchor(root, root));
    let mut other = root;
    other[16] = 8;
    assert!(!verify_anchor(root, other));
}
