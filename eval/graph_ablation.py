"""Compare hybrid retrieval with and without bounded multi-hop graph expansion."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.retrieval import KnowledgeEngine

engine = KnowledgeEngine()
rows = list(csv.DictReader((ROOT / "eval" / "questions.csv").open(encoding="utf-8")))[30:]
results = {"hybrid_no_graph": [], "hybrid_with_graph": []}
for row in rows:
    expected = row["expected_document_id"]
    for label, use_graph in (("hybrid_no_graph", False), ("hybrid_with_graph", True)):
        chunks, _, _, _ = engine._rank(row["question"], row["role"], use_graph, 5, "hybrid")
        results[label].append((expected, [chunk["document_id"] for chunk in chunks]))

metrics = {}
for label, items in results.items():
    answerable = [(expected, ranked) for expected, ranked in items if expected]
    hits = [(expected, ranked) for expected, ranked in answerable if expected in ranked]
    reciprocal_ranks = [1 / (ranked.index(expected) + 1) if expected in ranked else 0
                        for expected, ranked in answerable]
    metrics[label] = {
        "recall_at_5": round(len(hits) / len(answerable), 4) if answerable else 0,
        "mrr": round(sum(reciprocal_ranks) / len(reciprocal_ranks), 4) if reciprocal_ranks else 0,
        "answerable": len(answerable),
        "unanswerable": len(items) - len(answerable),
    }

report = {
    "split": "held-out rows 31-60",
    "embedding_backend": engine.embedding_backend,
    "metrics": metrics,
    "note": "Small synthetic benchmark. Graph expansion is an ablation, not proof of production quality. Inspect query-level failures before claiming improvement.",
}
(ROOT / "eval" / "graph_ablation_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
