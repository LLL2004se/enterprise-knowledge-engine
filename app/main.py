
import secrets
import os
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles

from app.schemas import QueryRequest, QueryResponse, HealthResponse
from app.retrieval import KnowledgeEngine


app = FastAPI(
    title="Enterprise Knowledge Intelligence Engine",
    version="1.0.0",
    description="Access-aware hybrid GraphRAG knowledge assistant",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

engine = KnowledgeEngine()

app.mount(
    "/static",
    StaticFiles(directory=str(Path(__file__).resolve().parents[1] / "static")),
    name="static",
)

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

API_KEYS = {
    "engineer": os.getenv("ENGINEER_API_KEY", ""),
    "manager": os.getenv("MANAGER_API_KEY", ""),
}


def get_authenticated_role(api_key: str = Security(api_key_header)) -> str:
    if not api_key:
        raise HTTPException(status_code=401, detail="Missing API key")

    for role, expected_key in API_KEYS.items():
        if expected_key and secrets.compare_digest(api_key, expected_key):
            return role

    raise HTTPException(status_code=401, detail="Invalid API key")


@app.get("/health", response_model=HealthResponse)
def health():
    s = engine.stats()
    return {"status": "ok", **s}


@app.post("/query", response_model=QueryResponse)
def query(
    request: QueryRequest,
    authenticated_role: str = Depends(get_authenticated_role),
):
    return engine.query(
        request.question,
        authenticated_role,
        request.top_k,
        request.use_graph,
    )


@app.get("/stats")
def stats(
    authenticated_role: str = Depends(get_authenticated_role),
):
    return engine.stats()

@app.get("/")
def root():
    return {
        "name": "Enterprise Knowledge Intelligence Engine",
        "docs": "/docs",
        "health": "/health",
    }
