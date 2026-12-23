//! Path confidence: C_path = C_claim × ∏ C_edge × gamma^(path_len - 1)
//!
//! `path_len` is the number of edges, which is `edge_confs.len()`.

pub fn propagate_confidence(c_claim: f64, edge_confs: &[f64], gamma: f64) -> f64 {
    let product = edge_confs.iter().copied().fold(1.0_f64, |acc, c| acc * c);
    let exponent = edge_confs.len().saturating_sub(1) as i32;
    c_claim * product * gamma.powi(exponent)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn empty_path_returns_claim() {
        let value = propagate_confidence(0.8, &[], 0.85);
        assert!((value - 0.8).abs() < 1e-12);
    }

    #[test]
    fn two_edges_apply_one_decay() {
        let value = propagate_confidence(0.92, &[0.97, 0.95], 0.85);
        let expected = 0.92 * 0.97 * 0.95 * 0.85;
        assert!((value - expected).abs() < 1e-12);
    }
}
