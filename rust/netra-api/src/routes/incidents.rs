use crate::state::{AppState, Page, PageQuery};
use axum::extract::{Path, Query, State};
use axum::http::StatusCode;
use axum::Json;
use serde_json::{json, Value};

pub async fn list(
    State(state): State<AppState>,
    Query(query): Query<PageQuery>,
) -> Json<Page> {
    let page = query.page.unwrap_or(1).max(1);
    let limit = query.limit.unwrap_or(20).clamp(1, 100);
    let start = (page - 1) * limit;
    let items = state
        .incidents
        .iter()
        .skip(start)
        .take(limit)
        .cloned()
        .collect();
    Json(Page {
        page,
        limit,
        total: state.incidents.len(),
        items,
    })
}

pub async fn get(
    State(state): State<AppState>,
    Path(id): Path<String>,
) -> Result<Json<Value>, StatusCode> {
    state
        .incidents
        .iter()
        .find(|item| item["id"].as_str() == Some(id.as_str()))
        .cloned()
        .map(Json)
        .ok_or(StatusCode::NOT_FOUND)
}

pub async fn evidence_chain(
    State(state): State<AppState>,
    Path(id): Path<String>,
) -> Result<Json<Value>, StatusCode> {
    let incident = state
        .incidents
        .iter()
        .find(|item| item["id"].as_str() == Some(id.as_str()))
        .ok_or(StatusCode::NOT_FOUND)?;
    let chain = incident.get("evidence_chain").cloned().unwrap_or_else(|| {
        json!({
            "status": "UNSUPPORTED",
            "confidence": 0.0,
            "path": [],
            "cids": [],
        })
    });
    Ok(Json(chain))
}
