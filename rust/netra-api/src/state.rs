use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::path::{Path, PathBuf};
use std::sync::Arc;

#[derive(Clone)]
pub struct AppState {
    pub incidents: Arc<Vec<Value>>,
    pub root: PathBuf,
}

#[derive(Debug, Serialize)]
pub struct Page {
    pub page: usize,
    pub limit: usize,
    pub total: usize,
    pub items: Vec<Value>,
}

#[derive(Debug, Deserialize)]
pub struct PageQuery {
    pub page: Option<usize>,
    pub limit: Option<usize>,
}

impl AppState {
    pub fn load() -> Self {
        let root = workspace_root();
        let path = root.join("data/seeds/sample_incidents.json");
        let incidents = fs_incidents(&path);
        Self {
            incidents: Arc::new(incidents),
            root,
        }
    }
}

fn workspace_root() -> PathBuf {
    if let Ok(root) = std::env::var("NETRA_ROOT") {
        return PathBuf::from(root);
    }
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn fs_incidents(path: &Path) -> Vec<Value> {
    match std::fs::read_to_string(path) {
        Ok(raw) => serde_json::from_str(&raw).unwrap_or_default(),
        Err(_) => Vec::new(),
    }
}
