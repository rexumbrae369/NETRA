use crate::state::AppState;
use axum::extract::State;
use axum::Json;
use netra_verify::recompute_cid;
use serde::Deserialize;
use serde_json::{json, Value};

#[derive(Deserialize)]
pub struct CidRequest {
    pub text: String,
}

pub async fn cid(Json(body): Json<CidRequest>) -> Json<Value> {
    Json(json!({ "cid": recompute_cid(body.text.as_bytes()) }))
}

pub async fn epoch_root(State(state): State<AppState>) -> Json<Value> {
    let path = state.root.join("data/epochs/epoch-1.json");
    match std::fs::read_to_string(path) {
        Ok(raw) => Json(serde_json::from_str(&raw).unwrap_or_else(|_| json!({ "status": "unparsed" }))),
        Err(_) => Json(json!({ "status": "no-epoch" })),
    }
}
