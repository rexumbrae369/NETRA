"""FastAPI application factory for NETRA."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from netra import __version__
from netra.api.routers import billing, evidence, incidents
from netra.graph.client import get_graph_client
from netra.rustlib import rust_available

try:
    import psycopg  # type: ignore[import-untyped]
except Exception:  # pragma: no cover
    psycopg = None  # type: ignore[assignment]

try:
    import redis  # type: ignore[import-untyped]
except Exception:  # pragma: no cover
    redis = None  # type: ignore[assignment]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    load_dotenv()
    graph = get_graph_client()
    neo4j_ok = graph.connect()

    pg_ok = False
    dsn = os.environ.get("DATABASE_URL")
    if dsn and psycopg is not None:
        try:
            with psycopg.connect(dsn, connect_timeout=2) as conn:
                conn.execute("SELECT 1")
            pg_ok = True
        except Exception:
            pg_ok = False

    redis_ok = False
    redis_url = os.environ.get("REDIS_URL")
    if redis_url and redis is not None:
        try:
            r = redis.from_url(redis_url, socket_connect_timeout=2)
            redis_ok = bool(r.ping())
        except Exception:
            redis_ok = False

    app.state.services = {
        "neo4j": neo4j_ok,
        "postgres": pg_ok,
        "redis": redis_ok,
        "graph_backend": graph.backend,
    }
    try:
        yield
    finally:
        graph.close()


def create_app() -> FastAPI:
    app = FastAPI(
        title="NETRA — National Evidence, Trends & Reasoning Atlas",
        version=__version__,
        description="Verification-first AI-harm accountability observatory API.",
        lifespan=lifespan,
    )

    origins = [
        o.strip()
        for o in os.environ.get("NETRA_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
        if o.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins or ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(incidents.router)
    app.include_router(evidence.router)
    app.include_router(billing.router)

    @app.get("/health")
    def health() -> dict[str, object]:
        services = getattr(app.state, "services", {})
        return {
            "status": "ok",
            "version": __version__,
            "rust_core": rust_available(),
            "services": services,
        }

    return app


app = create_app()
