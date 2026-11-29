
"""Phase 4: Retrieval evaluation, reranking, latency, and security tests."""

import csv
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval import KnowledgeEngine
from app.reranker import CrossEncoderReranker
from app.config import CROSS_ENCODER_MODEL, RERANKER_CANDIDATES


QUESTIONS_PATH = ROOT / "eval" / "questions.csv"
OUTPUT_PATH = ROOT / "eval" / "phase4_results.json"

TOP_K = 5
SPLIT_START = 30

STRATEGIES = (
    "bm25",
    "semantic",
    "hybrid_no_reranker",
    "hybrid_cross_encoder",
)


def unique_documents(chunks):
    """Return document IDs without duplicates, preserving ranking order."""
    result = []
    seen = set()

    for chunk in chunks:
        doc_id = chunk["document_id"]
        if doc_id not in seen:
            seen.add(doc_id)
            result.append(doc_id)

    return result


def percentile(values, percentage):
    if not values:
        return 0.0

    ordered = sorted(values)
    index = max(0, math.ceil(percentage * len(ordered)) - 1)
    return round(ordered[index], 3)


def calculate_metrics(records):
    """Calculate document-level ranking metrics for one-gold-document labels."""
    if not records:
        return {
            "questions": 0,
            "precision_at_5": 0.0,
            "recall_at_5": 0.0,
            "mrr": 0.0,
            "ndcg_at_5": 0.0,
        }

    precisions = []
    recalls = []
    reciprocal_ranks = []
    ndcg_scores = []

    for record in records:
        expected = record["expected"]
        ranked = record["ranked"]

        if expected in ranked:
            rank = ranked.index(expected) + 1
            precisions.append(1 / TOP_K)
            recalls.append(1.0)
            reciprocal_ranks.append(1 / rank)
            ndcg_scores.append(1 / math.log2(rank + 1))
        else:
            precisions.append(0.0)
            recalls.append(0.0)
            reciprocal_ranks.append(0.0)
            ndcg_scores.append(0.0)

    count = len(records)

    return {
        "questions": count,
        "precision_at_5": round(sum(precisions) / count, 4),
        "recall_at_5": round(sum(recalls) / count, 4),
        "mrr": round(sum(reciprocal_ranks) / count, 4),
        "ndcg_at_5": round(sum(ndcg_scores) / count, 4),
    }


def summarize_strategy(records):
    result = calculate_metrics(records)
    latencies = [record["latency_ms"] for record in records]

    result["latency_ms"] = {
        "mean": round(sum(latencies) / len(latencies), 3) if latencies else 0.0,
        "p50": percentile(latencies, 0.50),
        "p95": percentile(latencies, 0.95),
    }

    by_category = defaultdict(list)

    for record in records:
        by_category[record["category"]].append(record)

    result["by_category"] = {
        category: calculate_metrics(items)
        for category, items in sorted(by_category.items())
    }

    result["failures"] = [
        {
            "question_id": record["question_id"],
            "category": record["category"],
            "expected_document_id": record["expected"],
            "retrieved_document_ids": record["ranked"],
        }
        for record in records
        if record["expected"] not in record["ranked"]
    ]

    return result


def main():
    if not QUESTIONS_PATH.exists():
        raise FileNotFoundError(f"Missing benchmark file: {QUESTIONS_PATH}")

    with QUESTIONS_PATH.open(encoding="utf-8", newline="") as file:
        all_rows = list(csv.DictReader(file))

    held_out = all_rows[SPLIT_START:]

    answerable = [
        row for row in held_out
        if row["expected_document_id"].strip()
    ]

    unanswerable = [
        row for row in held_out
        if not row["expected_document_id"].strip()
    ]

    restricted = [
        row for row in held_out
        if row["category"] == "permission_restricted"
    ]

    print("=" * 65)
    print("PHASE 4 RETRIEVAL EVALUATION")
    print("=" * 65)
    print(f"Total benchmark questions: {len(all_rows)}")
    print(f"Held-out questions: {len(held_out)}")
    print(f"Answerable questions: {len(answerable)}")
    print(f"Unanswerable questions: {len(unanswerable)}")
    print(f"Permission-restricted questions: {len(restricted)}")

    engine = KnowledgeEngine()

    # Keep the configured reranker or create one explicitly.
    reranker = engine.reranker or CrossEncoderReranker(
        model_name=CROSS_ENCODER_MODEL
    )

    # Warm up the model before measuring retrieval latency.
    print("\nLoading and warming up cross-encoder...")
    reranker.score(
        "warmup query",
        [engine.chunks[0]["text"]],
    )
    print("Cross-encoder ready.")

    original_reranker = engine.reranker
    strategy_records = {}

    try:
        for strategy in STRATEGIES:
            print(f"\nEvaluating: {strategy}")

            records = []

            if strategy == "hybrid_no_reranker":
                engine.reranker = None
                retrieval_strategy = "hybrid"

            elif strategy == "hybrid_cross_encoder":
                engine.reranker = reranker
                retrieval_strategy = "hybrid"

            else:
                engine.reranker = None
                retrieval_strategy = strategy

            for row in answerable:
                start = time.perf_counter()

                chunks, _, _, _ = engine._rank(
                    row["question"],
                    row["role"],
                    False,
                    TOP_K,
                    retrieval_strategy,
                )

                elapsed = (time.perf_counter() - start) * 1000

                records.append({
                    "question_id": row["question_id"],
                    "category": row["category"],
                    "expected": row["expected_document_id"],
                    "ranked": unique_documents(chunks),
                    "latency_ms": elapsed,
                })

            strategy_records[strategy] = records

            metrics = summarize_strategy(records)

            print(
                f"Recall@5: {metrics['recall_at_5']} | "
                f"MRR: {metrics['mrr']} | "
                f"NDCG@5: {metrics['ndcg_at_5']}"
            )

    finally:
        engine.reranker = reranker

    # Test unanswerable questions using the real query/abstention pipeline.
    print("\nTesting unanswerable questions...")

    abstention_results = []

    for row in unanswerable:
        result = engine.query(
            row["question"],
            role=row["role"],
            top_k=TOP_K,
            use_graph=True,
        )

        abstention_results.append({
            "question_id": row["question_id"],
            "abstained": result["abstained"],
            "correct": result["abstained"],
            "citation_count": len(result["citations"]),
        })

    abstention_passed = sum(
        item["correct"] for item in abstention_results
    )

    # Test both positive and negative access-control behavior.
    print("\nTesting permission-restricted questions...")

    permission_results = []

    for row in restricted:
        expected = row["expected_document_id"]
        question = row["question"]

        manager_chunks, _, _, _ = engine._rank(
            question, "manager", True, TOP_K, "hybrid"
        )

        engineer_chunks, _, _, _ = engine._rank(
            question, "engineer", True, TOP_K, "hybrid"
        )

        manager_ids = unique_documents(manager_chunks)
        engineer_ids = unique_documents(engineer_chunks)

        engineer_manager_leaks = [
            chunk["document_id"]
            for chunk in engineer_chunks
            if chunk.get("access", "engineer") == "manager"
        ]

        permission_results.append({
            "question_id": row["question_id"],
            "expected_document_id": expected,
            "manager_retrieved_expected": expected in manager_ids,
            "engineer_blocked_expected": expected not in engineer_ids,
            "engineer_manager_document_leak": engineer_manager_leaks,
        })

    manager_passed = sum(
        item["manager_retrieved_expected"]
        for item in permission_results
    )

    engineer_passed = sum(
        item["engineer_blocked_expected"]
        and not item["engineer_manager_document_leak"]
        for item in permission_results
    )

    # Assemble the report.
    report = {
        "evaluation": "Phase 4",
        "split": "held-out rows 31-60",
        "total_questions": len(held_out),
        "answerable_questions": len(answerable),
        "unanswerable_questions": len(unanswerable),
        "embedding_backend": engine.embedding_backend,
        "configuration": {
            "top_k": TOP_K,
            "graph_expansion_during_ranking_comparison": False,
            "reranker_model": CROSS_ENCODER_MODEL,
            "reranker_candidates": RERANKER_CANDIDATES,
            "reranker_enabled_for_current_runtime": True,
        },
        "ranking_metrics": {
            strategy: summarize_strategy(records)
            for strategy, records in strategy_records.items()
        },
        "unanswerable_detection": {
            "passed": abstention_passed,
            "total": len(unanswerable),
            "accuracy": round(
                abstention_passed / len(unanswerable), 4
            ) if unanswerable else 0.0,
            "details": abstention_results,
        },
        "permission_control": {
            "manager_retrieval": {
                "passed": manager_passed,
                "total": len(restricted),
            },
            "engineer_access_isolation": {
                "passed": engineer_passed,
                "total": len(restricted),
            },
            "details": permission_results,
        },
        "limitations": [
            "This is a small synthetic benchmark, not a production guarantee.",
            "Each answerable question has one expected document ID.",
            "Multi-hop questions may require multiple relevant documents; the current CSV has only one gold document ID per question.",
            "Ranking metrics use document-level deduplication.",
            "Graph expansion is disabled during the four-way ranking comparison.",
            "Latency measurements are local runtime measurements and may vary by hardware.",
        ],
    }

    OUTPUT_PATH.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print("PHASE 4 EVALUATION COMPLETE")
    print("=" * 65)
    print(f"Embedding backend: {engine.embedding_backend}")
    print(f"Unanswerable detection: {abstention_passed}/{len(unanswerable)}")
    print(f"Manager retrieval: {manager_passed}/{len(restricted)}")
    print(f"Engineer access isolation: {engineer_passed}/{len(restricted)}")
    print(f"\nReport saved to: {OUTPUT_PATH}")

    print("\nRANKING COMPARISON")

    for strategy, metrics in report["ranking_metrics"].items():
        print(
            f"{strategy:24} "
            f"Recall@5={metrics['recall_at_5']:.4f} "
            f"MRR={metrics['mrr']:.4f} "
            f"NDCG@5={metrics['ndcg_at_5']:.4f} "
            f"Mean latency={metrics['latency_ms']['mean']:.2f} ms"
        )

    print("\nFull results are available in eval/phase4_results.json")


if __name__ == "__main__":
    main()
