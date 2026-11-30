
import secrets
import os
import logging
import time
import json
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.responses import FileResponse
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.requests import Request

from app.schemas import QueryRequest, QueryResponse, HealthResponse
from app.retrieval import KnowledgeEngine

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(
                record,
                datefmt="%Y-%m-%dT%H:%M:%S",
            ),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data)


logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
)

for handler in logging.getLogger().handlers:
    handler.setFormatter(JsonFormatter())

logger = logging.getLogger("enterprise_knowledge_engine")


app = FastAPI(
    title="Enterprise Knowledge Intelligence Engine",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

limiter = Limiter(key_func=get_remote_address)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

@app.middleware("http")
async def request_logging_middleware(request, call_next):
    start_time = time.perf_counter()
    request_id = secrets.token_hex(8)

    try:
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start_time) * 1000

        response.headers["X-Request-ID"] = request_id

        logger.info(
            "request_id=%s method=%s path=%s status=%s duration_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )

        return response

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000

        logger.exception(
            "request_id=%s method=%s path=%s status=500 duration_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            duration_ms,
        )
        raise
    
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

@app.post("/demo/query", response_model=QueryResponse)
@limiter.limit("10/minute")
def demo_query(request: Request, query_request: QueryRequest):
    return engine.query(
        query_request.question,
        "engineer",
        min(query_request.top_k, 5),
        query_request.use_graph,
    )

@app.get("/demo/metrics")
@limiter.limit("10/minute")
def demo_metrics(request: Request):
    monitoring = engine.stats()["monitoring"]

    return {
        "total_queries": monitoring["total_queries"],
        "successful_answers": monitoring["successful_answers"],
        "abstained_queries": monitoring["abstained_queries"],
        "average_query_latency_ms": monitoring["average_query_latency_ms"],
        "abstention_rate_percent": monitoring["abstention_rate_percent"],
    }

@app.get("/stats")
def stats(
    authenticated_role: str = Depends(get_authenticated_role),
):
    return engine.stats()

@app.get("/")
def root():
    return FileResponse(
        Path(__file__).resolve().parents[1] / "static" / "index.html"
    )
