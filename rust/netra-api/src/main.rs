mod routes;
mod state;

use crate::state::AppState;
use axum::routing::{get, post};
use axum::Router;
use std::net::SocketAddr;
use tower_http::cors::{Any, CorsLayer};
use tower_http::trace::TraceLayer;

#[tokio::main]
async fn main() {
    tracing_subscriber::fmt()
        .with_env_filter(
            tracing_subscriber::EnvFilter::try_from_default_env()
                .unwrap_or_else(|_| "netra_api=info,tower_http=info".into()),
        )
        .init();

    let state = AppState::load();
    let cors = CorsLayer::new()
        .allow_origin(Any)
        .allow_methods(Any)
        .allow_headers(Any);

    let app = Router::new()
        .route("/health", get(routes::health::health))
        .route("/incidents", get(routes::incidents::list))
        .route("/incidents/:id", get(routes::incidents::get))
        .route(
            "/incidents/:id/evidence-chain",
            get(routes::incidents::evidence_chain),
        )
        .route("/evidence/cid", post(routes::evidence::cid))
        .route("/evidence/epoch", get(routes::evidence::epoch_root))
        .layer(TraceLayer::new_for_http())
        .layer(cors)
        .with_state(state);

    let port: u16 = std::env::var("NETRA_RUST_PORT")
        .ok()
        .and_then(|value| value.parse().ok())
        .unwrap_or(8088);
    let addr = SocketAddr::from(([0, 0, 0, 0], port));
    tracing::info!("netra-api listening on {addr}");
    let listener = tokio::net::TcpListener::bind(addr).await.expect("bind");
    axum::serve(listener, app).await.expect("serve");
}
