# NETRA confidence decay helpers (Mojo 1.0)
#
# Mirrors `rust/netra-verify/src/decay.rs`:
#   C_path = C_claim * prod(C_edge) * gamma^(path_len - 1)

from collections import List


fn propagate_confidence(c_claim: Float64, edge_confs: List[Float64], gamma: Float64 = 0.85) -> Float64:
    var product: Float64 = 1.0
    var n = len(edge_confs)
    for i in range(n):
        product *= edge_confs[i]
    var decay: Float64 = 1.0
    if n > 1:
        for _ in range(n - 1):
            decay *= gamma
    return c_claim * product * decay


fn main() raises:
    var edges = List[Float64](0.97, 0.99)
    var score = propagate_confidence(0.92, edges, 0.85)
    print("Propagated confidence:", score)
