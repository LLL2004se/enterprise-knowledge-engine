from pydantic import BaseModel, Field
from typing import Literal

class QueryRequest(BaseModel):
    question: str = Field(min_length=5, max_length=1200, pattern=r".*\S.*")
    role: Literal["engineer", "manager"] = "engineer"
    top_k: int = Field(default=5, ge=1, le=10)
    use_graph: bool = True

class Citation(BaseModel):
    document_id: str
    title: str
    chunk_id: str
    excerpt: str
    provenance: str = "document"

class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]
    relationship_path: list[str]
    abstained: bool
    retrieval_mode: str
    trace_id: str
    retrieval_diagnostics: list[dict] = Field(default_factory=list)
    graph_evidence: list[dict] = Field(default_factory=list)

class HealthResponse(BaseModel):
    status: str
    documents: int
    graph_nodes: int
    graph_edges: int
    chunks: int = 0
    embedding_backend: str = "unknown"
    embedding_index: str = "unknown"
