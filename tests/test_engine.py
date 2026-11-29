import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.retrieval import KnowledgeEngine

def test_corpus_and_graph_exist():
    engine=KnowledgeEngine(); stats=engine.stats()
    assert stats["documents"] >= 120
    assert stats["graph_nodes"] >= 30
    assert stats["graph_edges"] > 0

def test_query_returns_citations():
    engine=KnowledgeEngine()
    result=engine.query("Who owns service SVC-002?",role="engineer")
    assert result["citations"]
    assert result["trace_id"]

def test_manager_only_documents_are_hidden_from_engineer():
    engine=KnowledgeEngine()
    engineer=engine.query("What does leadership policy note 01 require for release exceptions?",role="engineer")
    manager=engine.query("What does leadership policy note 01 require for release exceptions?",role="manager")
    assert all(not c["document_id"].startswith("leadership_") for c in engineer["citations"])
    assert any(c["document_id"].startswith("leadership_") for c in manager["citations"])

def test_unknown_question_abstains():
    engine=KnowledgeEngine()
    result=engine.query("What is the cafeteria menu for building 99?")
    assert result["abstained"] is True


def test_retrieval_diagnostics_are_returned():
    engine = KnowledgeEngine()
    result = engine.query("Who owns service SVC-002?")
    assert result["retrieval_diagnostics"]
    item = result["retrieval_diagnostics"][0]
    assert {"dense_score", "bm25_score", "rrf_score", "dense_rank", "bm25_rank"} <= set(item)

def test_strategy_comparison_returns_distinct_modes():
    engine = KnowledgeEngine()

    _, _, semantic_mode, _ = engine._rank(
        "Who owns service SVC-002?",
        "engineer",
        False,
        5,
        "semantic",
    )

    _, _, bm25_mode, _ = engine._rank(
        "Who owns service SVC-002?",
        "engineer",
        False,
        5,
        "bm25",
    )

    _, _, hybrid_mode, _ = engine._rank(
        "Who owns service SVC-002?",
        "engineer",
        False,
        5,
        "hybrid",
    )

    assert semantic_mode == "semantic"
    assert bm25_mode == "bm25"

    assert hybrid_mode in (
        "hybrid",
        "hybrid+cross-encoder",
    )


def test_multi_hop_graph_traversal_returns_relationships():
    engine = KnowledgeEngine()
    paths, indexes, edges = engine._graph_expand("Trace dependencies from SVC-002", "engineer")
    assert paths
    assert indexes
    assert edges
    assert any(edge["relation"] in {"DEPENDS_ON", "OWNED_BY"} for edge in edges)
    assert all("source" in edge and "target" in edge and "relation" in edge for edge in edges)


def test_query_exposes_graph_provenance():
    engine = KnowledgeEngine()
    result = engine.query("Who owns service SVC-002 and what does it depend on?")
    assert "graph_evidence" in result
    assert result["graph_evidence"]
    assert all("relation" in edge and "source" in edge and "target" in edge for edge in result["graph_evidence"])


def test_graph_traversal_blocks_manager_only_provenance_for_engineers():
    engine = KnowledgeEngine()

    engine.graph.add_edge(
        "SVC-002",
        "MANAGER-ONLY-TEST-NODE",
        relation="REQUIRES_APPROVAL",
        provenance="leadership_001",
    )

    _, _, engineer_edges = engine._graph_expand("SVC-002", "engineer")
    _, _, manager_edges = engine._graph_expand("SVC-002", "manager")

    assert not any(
        edge.get("provenance") == "leadership_001"
        for edge in engineer_edges
    )

    assert any(
        edge.get("provenance") == "leadership_001"
        for edge in manager_edges
    )
def test_cross_encoder_reranks_hybrid_candidates():
    engine = KnowledgeEngine()

    class FakeReranker:
        def score(self, question, documents):
            # Higher scores indicate stronger relevance.
            return list(range(len(documents)))

    engine.reranker = FakeReranker()

    _, _, mode, details = engine._rank(
        "Who owns service SVC-002?",
        "engineer",
        True,
        5,
        "hybrid",
    )

    assert mode == "hybrid+graph+cross-encoder"
    assert details

    scores = [
        item["cross_encoder_score"]
        for item in details
    ]

    assert all(score is not None for score in scores)
    assert scores == sorted(scores, reverse=True)
    assert all(item["reranked"] for item in details)


def test_cross_encoder_does_not_change_semantic_strategy():
    engine = KnowledgeEngine()

    class FakeReranker:
        def score(self, question, documents):
            raise AssertionError(
                "Cross-encoder should only run for hybrid retrieval."
            )

    engine.reranker = FakeReranker()

    _, _, mode, _ = engine._rank(
        "Who owns service SVC-002?",
        "engineer",
        False,
        5,
        "semantic",
    )

    assert mode == "semantic"
