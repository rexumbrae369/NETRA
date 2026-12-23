use axum::Json;
use netra_verify::recompute_cid;
use serde_json::{json, Value};

pub async fn health() -> Json<Value> {
    let cid = recompute_cid(b"netra-health");
    Json(json!({
        "status": "ok",
        "rust_core": cid.starts_with("bafkrei"),
    }))
}
