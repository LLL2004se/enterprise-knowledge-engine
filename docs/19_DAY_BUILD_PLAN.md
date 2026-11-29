# 19-Day Build Plan — Enterprise Knowledge Intelligence Engine

This follows Project 01's schedule in the source PDF (pages 3–4). A day means roughly 3–4 focused hours; adjust based on your pace.

| Days | Deliverable | Verification |
|---|---|---|
| 1–3 | Freeze schema, generate 120-document corpus, label questions, implement vector-only baseline | Ingestion is repeatable; baseline Recall@5/MRR is saved |
| 4–6 | Stable IDs, metadata, document versions, lexical index and RRF | Re-running ingestion produces the same IDs; hybrid ranking is testable |
| 7–10 | Build graph from service catalog and selected incident relations; attach provenance; bounded multi-hop traversal | Every edge has a source document; traversal is capped |
| 11–13 | Reranking, token-budgeted context, role filtering, citation checks and abstention | Restricted docs never appear for engineer role; unsupported questions abstain |
| 14–16 | Dense vs hybrid vs hybrid+graph ablations; inspect failures and tune only on development questions | Held-out questions are not used for tuning |
| 17–19 | Deploy API/UI; health checks, trace IDs, latency logs, regression tests and reproducible eval | Fresh setup reproduces API, tests and benchmark |

## Daily order

1. Read the day's scope and write down the expected artifact.
2. Implement only that slice.
3. Run tests and save evidence of the result.
4. Record one failure, one trade-off and one next action.
5. Commit the working state to Git.

## Final acceptance checklist

- [ ] 120–200 documents and 20–30 services represented
- [ ] Service, team and incident entities represented
- [ ] Three relationship types with provenance
- [ ] 60 questions with 30 held-out tests
- [ ] Vector-only, hybrid and graph-enhanced comparisons
- [ ] Role filtering before retrieval and graph hydration
- [ ] Citation checks and abstention tests
- [ ] API, minimal UI, health endpoint and deployment instructions
- [ ] Latency/cost measurements and documented limitations
- [ ] README, reproducible setup and interview narrative
