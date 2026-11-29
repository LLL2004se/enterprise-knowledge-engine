# Enterprise Knowledge Intelligence Engine


![Python Tests](https://github.com/LLL2004se/enterprise-knowledge-engine/actions/workflows/tests.yml/badge.svg)

An access-aware enterprise knowledge assistant built with **FastAPI, hybrid retrieval, and GraphRAG**. It answers questions over a synthetic enterprise knowledge base, retrieves supporting evidence, enforces role-based document access, and provides explainable retrieval provenance.

## 1. Project Overview

The Enterprise Knowledge Intelligence Engine demonstrates how enterprise knowledge can be searched and queried securely using a combination of lexical retrieval, semantic retrieval, and graph-based context expansion.

### Core capabilities

- Hybrid retrieval using BM25, semantic retrieval, and Reciprocal Rank Fusion (RRF).
- GraphRAG with bounded multi-hop graph expansion.
- Role-based access for engineer and manager users.
- API-key authentication using the `X-API-Key` header.
- Evidence-backed answers with document citations.
- Abstention when the system cannot adequately answer a question.
- Retrieval diagnostics, trace IDs, and graph provenance.
- FastAPI backend and browser-based interface.
- Docker-based deployment with a health check and non-root container user.

## 2. Architecture

The high-level request flow is:


```mermaid
flowchart TD
    A[User] --> B[FastAPI Application]
    B --> C[API Key Authentication]
    C --> D[Role-Based Access Control]
    D --> E[Query Processing]

    E --> F[BM25 Retrieval]
    E --> G[TF-IDF Retrieval]
    E --> H[Knowledge Graph Retrieval]

    F --> I[Hybrid Retrieval]
    G --> I
    H --> I

    I --> J[Access Control Filtering]
    J --> K[Context Selection]
    K --> L[Answer Generation]
    L --> M[Answer and Citations]

    N[Evaluation Pipeline] --> O[Retrieval Metrics]
```


```text
                 User
                  |
                  v
          FastAPI Application
                  |
                  v
          API-Key Authentication
                  |
                  v
          Role-Based Access Control
                  |
                  v
          Retrieval Pipeline
           /      |       \
          v       v        v
        BM25   Semantic   GraphRAG
          \       |        /
           \      v       /
            Hybrid Fusion
                  |
                  v
          Evidence Selection
                  |
                  v
          Answer / Abstention
                  |
                  v
          Citations and Trace
```

### Main technologies

- Python 3.11
- FastAPI
- Pydantic
- BM25 lexical retrieval
- TF-IDF fallback semantic retrieval
- Reciprocal Rank Fusion
- Graph-based multi-hop retrieval
- Cross-encoder reranking (optional)
- Docker and Docker Compose
- Pytest

## 3. Dataset

The project uses a synthetic enterprise knowledge corpus.

The current runtime reports:

| Component | Count |
|---|---:|
| Documents | 120 |
| Chunks | 120 |
| Graph nodes | 48 |
| Graph edges | 88 |

The knowledge base includes enterprise services, teams, incidents, and access-restricted information.

These are synthetic project data, not real company records.

## 4. Project Structure

```text
enterprise-knowledge-engine/
|
|-- app/
|   |-- main.py
|   |-- schemas.py
|   |-- retrieval.py
|   |-- config.py
|   |-- ingest.py
|
|-- data/
|   |-- knowledge documents and graph data
|
|-- docs/
|   |-- project documentation
|
|-- eval/
|   |-- run_eval.py
|   |-- phase4_eval.py
|   |-- phase4_results.json
|   |-- graph_ablation.py
|   |-- graph_ablation_results.json
|   |-- questions.csv
|
|-- scripts/
|   |-- generate_data.py
|
|-- static/
|   |-- browser interface
|
|-- tests/
|   |-- automated tests
|
|-- Dockerfile
|-- docker-compose.yml
|-- requirements.txt
|-- requirements-embeddings.txt
|-- .env.example
|-- .gitignore
|-- .dockerignore
|-- README.md
```

## 5. Local Installation

### Requirements

- Python 3.11
- Git
- Windows, Linux, or macOS

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd enterprise-knowledge-engine
```

Replace the placeholder with the actual repository URL after publishing.

### Step 2: Create a virtual environment

Windows:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
```

Linux/macOS:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create your local environment file:

Windows:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Open `.env` and configure two different, randomly generated API keys:

```env
ENGINEER_API_KEY=replace_with_a_secure_engineer_key
MANAGER_API_KEY=replace_with_a_different_secure_manager_key
```

Do not commit `.env` or share its contents.

The example environment file contains safe placeholders. A hosted LLM API key is optional unless you configure and use an LLM provider.

### Step 5: Generate data and ingest

```bash
python scripts/generate_data.py
python -m app.ingest
```

### Step 6: Start the application

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The application should be available at:

- Browser interface: `http://127.0.0.1:8000/static/index.html`
- Health: `http://127.0.0.1:8000/health`
- Statistics: `http://127.0.0.1:8000/stats`

Swagger, ReDoc, and the OpenAPI schema are disabled in the current hardened configuration.

## 6. API Authentication

The `/query` endpoint requires a valid API key.

The application recognizes two roles:

| API key | Authenticated role |
|---|---|
| `ENGINEER_API_KEY` | engineer |
| `MANAGER_API_KEY` | manager |

The authenticated role is derived from the API key, not from the request body.

This prevents a user with an engineer key from obtaining manager access simply by changing the `role` field.

### Query endpoint

```text
POST /query
```

Required header:

```text
X-API-Key: YOUR_API_KEY
```

Example PowerShell request:

```powershell
$headers = @{
    "X-API-Key" = "YOUR_ENGINEER_API_KEY"
}

$body = @{
    question = "What services are available?"
    role = "engineer"
    top_k = 5
    use_graph = $true
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/query" `
    -Method Post `
    -Headers $headers `
    -ContentType "application/json" `
    -Body $body
```

Replace the example key with the engineer key stored locally in `.env`. Never paste a real key into public documentation.

### Request validation

| Field | Validation |
|---|---|
| question | 5–1200 characters, non-whitespace |
| role | engineer or manager; defaults to engineer |
| top_k | Integer from 1 to 10; defaults to 5 |
| use_graph | Boolean; defaults to true |

Although `role` is accepted by the request schema, the authenticated API-key role determines the effective access level.

### Other endpoints

| Endpoint | Authentication |
|---|---|
| `GET /` | Public |
| `GET /health` | Public |
| `GET /stats` | Public |
| `POST /query` | API key required |
| `/static/*` | Public static interface |

Documentation endpoints `/docs`, `/redoc`, and `/openapi.json` are disabled.

## 7. Docker Deployment

Docker and Docker Compose are supported.

Make sure Docker Desktop is running and that the local `.env` file contains valid engineer and manager API keys.

### Build and start

```bash
docker compose up --build -d
```

### Check container status

```bash
docker compose ps
```

### View logs

```bash
docker compose logs -f knowledge-engine
```

### Stop the application

```bash
docker compose down
```

### Docker security features

- Python 3.11 slim base image.
- Application runs as a non-root user.
- Health check configured.
- Restart policy enabled.
- Environment configuration kept outside the image.
- Persistent data directory mounted through Docker Compose.

## 8. Phase 3: GraphRAG

The GraphRAG implementation introduces bounded graph expansion to retrieve related enterprise context.

Features include:

- Multi-hop graph traversal.
- Bounded expansion of up to three hops.
- Explainable relationship paths.
- Provenance tracking.
- Access-aware graph traversal.

Evaluation files:

```text
eval/graph_ablation.py
eval/graph_ablation_results.json
```

## 9. Phase 4: Retrieval Evaluation

The Phase 4 benchmark contains 60 questions, with a held-out evaluation set of 30 questions:

| Category | Questions |
|---|---:|
| Answerable | 22 |
| Unanswerable | 8 |
| Permission-restricted | 8 |

The benchmark compares BM25, semantic retrieval, hybrid retrieval, and cross-encoder reranking.

### Measured results

**Embedding backend: TF-IDF fallback**

| Retrieval method | Recall@5 | MRR | NDCG@5 | Mean latency |
|---|---:|---:|---:|---:|
| BM25 | 1.0000 | 0.9432 | 0.9573 | 2.04 ms |
| Semantic | 1.0000 | 0.9545 | 0.9664 | 1.75 ms |
| Hybrid without reranker | 1.0000 | 0.9356 | 0.9514 | 3.07 ms |
| Hybrid with cross-encoder | 0.9091 | 0.9091 | 0.9091 | 759.59 ms |

### Additional benchmark checks

| Check | Result |
|---|---:|
| Unanswerable detection | 8/8 |
| Manager retrieval | 8/8 |
| Engineer access isolation | 8/8 |

### Interpretation

In this benchmark run:

- BM25, semantic retrieval, and hybrid retrieval without reranking achieved Recall@5 of 1.0.
- Semantic retrieval achieved the highest MRR and NDCG@5 among the compared methods.
- Cross-encoder reranking reduced retrieval metrics and increased latency substantially.
- The standard runtime therefore keeps reranking disabled.

**Important evaluation notes:**

- The semantic backend recorded for this run was `tfidf-fallback`, not a Sentence Transformers embedding backend.
- The benchmark is small and uses synthetic data.
- Results do not establish performance on real enterprise datasets.
- Latency depends on local hardware and execution conditions.
- The benchmark's results are available in `eval/phase4_results.json`.

Run the evaluation:

```bash
python eval/phase4_eval.py
```

The script runs the benchmark and saves the results to:

```text
eval/phase4_results.json
```

## 10. Phase 5: Security and Production-Readiness Hardening

The project includes several security and deployment improvements:

- API-key authentication.
- Separate engineer and manager credentials.
- Role derivation from authenticated credentials.
- Constant-time API-key comparison using `secrets.compare_digest`.
- Request validation using Pydantic.
- Disabled interactive API documentation endpoints.
- Non-root Docker execution.
- `.env` exclusion through `.gitignore` and `.dockerignore`.
- Container health checks.
- Persistent data configuration.

### Security limitations

This project is a portfolio implementation and should not be described as fully production-ready.

Further work would be needed before a real enterprise deployment, including:

- Integration with an identity provider and centralized authorization.
- TLS termination and secure network configuration.
- API rate limiting and abuse protection.
- Managed secret storage and key rotation.
- Persistent, scalable vector and graph databases.
- Audit logging and monitoring.
- Security testing and penetration testing.
- Review of LLM provider data-handling policies if hosted models are enabled.

The health, statistics, and static interface endpoints are public in the current implementation.

## 11. Running Tests

Run the automated test suite:

```bash
python -m pytest -q
```

The latest previously verified test run reported:

```text
11 passed
```

Run the tests again after making code or configuration changes.

## 12. Known Limitations

- Synthetic enterprise data rather than real enterprise documents.
- TF-IDF fallback is used in the recorded Phase 4 evaluation.
- Embedding index is currently in-memory.
- The graph and retrieval implementation is intended as a portfolio-scale system.
- No production identity provider is integrated.
- API keys are configured locally through environment variables.
- The evaluation benchmark is limited in size and scope.
- The current benchmark does not demonstrate production-scale throughput.

## 13. Future Improvements

Potential next steps:

- Integrate a persistent vector database.
- Add a persistent graph database.
- Evaluate Sentence Transformers embeddings against the TF-IDF fallback.
- Improve multi-document and multi-hop answer evaluation.
- Add LLM-based answer generation with stronger citation verification.
- Add observability, structured audit logs, and tracing.
- Add automated CI/CD and security scanning.
- Expand the benchmark with larger and more realistic enterprise datasets.

## 14. Author

**Lokesh Bhandari**

Enterprise Knowledge Intelligence Engine

Built as an AI engineering portfolio project demonstrating retrieval systems, GraphRAG, access-aware knowledge retrieval, evaluation, and application hardening.

## 15 Application Screenshots

Screenshots of the Enterprise Knowledge Intelligence Engine will be added here.
![Application Interface](screenshots/project1.png)
