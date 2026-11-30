
# Enterprise Knowledge Intelligence Engine

## System Architecture

This document describes the architecture of the Enterprise Knowledge Intelligence Engine, including document ingestion, hybrid retrieval, GraphRAG, access control, monitoring, and deployment.

## Architecture Diagram

```mermaid
flowchart TB
    USER["User / Browser"] --> UI["Web Interface"]
    UI --> API["FastAPI Application"]

    API --> ROUTER{"API Endpoint"}

    ROUTER -->|POST /query| AUTH["API Key Authentication"]
    ROUTER -->|POST /demo/query| DEMO["Public Demo - Rate Limited"]
    ROUTER -->|GET /health| HEALTH["Health Check"]
    ROUTER -->|GET /demo/metrics| METRICS["Public Aggregate Metrics"]
    ROUTER -->|GET /stats| AUTH

    AUTH --> RBAC["Role Resolution: Engineer / Manager"]
    RBAC --> ENGINE["Knowledge Engine"]
    DEMO --> ENGINE

    DOCS["Knowledge Documents"] --> INGEST["Document Ingestion and Chunking"]
    INGEST --> INDEX["In-Memory Retrieval Index"]
    INGEST --> KG["Knowledge Graph"]

    ENGINE --> HYBRID["Hybrid Retrieval"]
    INDEX --> HYBRID

    HYBRID --> BM25["BM25 Lexical Retrieval"]
    HYBRID --> TFIDF["TF-IDF Semantic Fallback"]

    BM25 --> RRF["Reciprocal Rank Fusion"]
    TFIDF --> RRF

    ENGINE --> GRAPH["GraphRAG: Access-Aware Multi-Hop Retrieval"]
    KG --> GRAPH

    RRF --> CONTEXT["Evidence and Context Assembly"]
    GRAPH --> CONTEXT

    CONTEXT --> RERANK["Optional Cross-Encoder Reranking"]
    RERANK --> ANSWER["Answer or Abstention"]
    ANSWER --> RESPONSE["Citations, Provenance, Diagnostics and Trace ID"]
    RESPONSE --> UI

    ENGINE --> MON["Query Monitoring"]
    MON --> METRICS

    API --> LOGS["Structured JSON Application Logs"]
    API --> TRACE["Request IDs and Query Trace IDs"]
    API --> LIMIT["Rate Limiting"]

    subgraph DEPLOY["Deployment and CI"]
        DOCKER["Docker Container"]
        RENDER["Render Hosting"]
        CI["GitHub Actions CI: Tests, Audit and Docker Build"]
        DOCKER --> RENDER
        CI -.-> DOCKER
    end

    API -.-> DOCKER
```

## Main Components

### 1. Frontend
- HTML, CSS, and JavaScript interface.
- Sends knowledge queries to the FastAPI backend.
- Displays answers, citations, and monitoring information.

### 2. Backend
- Built using FastAPI.
- Provides authenticated and public demo endpoints.
- Validates requests using Pydantic schemas.

### 3. Document Ingestion
- Processes enterprise knowledge documents.
- Splits documents into chunks.
- Builds retrieval indexes and a knowledge graph.

### 4. Hybrid Retrieval
- BM25 performs lexical retrieval.
- TF-IDF provides semantic similarity fallback.
- Reciprocal Rank Fusion combines ranked retrieval results.

### 5. GraphRAG
- Uses knowledge graph relationships.
- Supports access-aware, bounded multi-hop retrieval.
- Adds relationship evidence to retrieved context.

### 6. Security and Access Control
- API-key authentication.
- Separate engineer and manager roles.
- Role-based document filtering.
- Rate limiting on public demo endpoints.

### 7. Answer and Evidence
- Returns answers supported by retrieved evidence.
- Includes citations and provenance.
- Supports abstention when evidence is insufficient.
- Provides retrieval diagnostics and trace IDs.

### 8. Monitoring
- Tracks query counts and successful answers.
- Tracks abstentions and average query latency.
- Exposes aggregate metrics through the demo dashboard.
- Uses structured application logs and request IDs.

### 9. Deployment and CI
- Docker containerization.
- Render hosting.
- GitHub Actions automated tests.
- Dependency vulnerability auditing.
- Docker image build verification.

## Current Implementation Notes

- The semantic retrieval fallback uses TF-IDF.
- The retrieval index and monitoring metrics are in-memory.
- Cross-encoder reranking is optional and experimental.
- The knowledge graph supports bounded multi-hop retrieval.
- GitHub Actions performs CI checks and Docker builds; deployment is managed separately.
