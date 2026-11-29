"""Load source documents, create stable chunks, lexical index and graph provenance."""
import csv, json, re, hashlib
from pathlib import Path
from typing import Any
import networkx as nx
from app.bm25 import BM25Okapi
from app.config import DOCS_DIR, CATALOG_PATH, GRAPH_PATH, DATA_DIR

TOKEN_RE = re.compile(r"[a-zA-Z0-9_-]+")

def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())

def stable_id(value: str, prefix: str) -> str:
    return f"{prefix}_{hashlib.sha1(value.encode('utf-8')).hexdigest()[:12]}"

def read_sources() -> list[dict[str, Any]]:
    sources = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        title = next((x.lstrip('# ').strip() for x in lines if x.startswith('# ')), path.stem)
        meta = {}
        for line in lines:
            if line.startswith("<!--") and line.endswith("-->"):
                for item in line[4:-3].split(";"):
                    if "=" in item:
                        k, v = item.strip().split("=", 1); meta[k.strip()] = v.strip()
        body = "\n".join(x for x in lines if not x.startswith("<!--"))
        sources.append({"document_id": path.stem, "title": title, "text": body,
                        "access": meta.get("access", "engineer"), "source_type": meta.get("type", "runbook")})
    return sources

def make_chunks(sources: list[dict], max_words: int = 130, overlap: int = 25) -> list[dict]:
    chunks = []
    for source in sources:
        words = source["text"].split()
        start = 0; index = 0
        while start < len(words):
            part = words[start:start + max_words]
            text = " ".join(part)
            if text.strip():
                chunks.append({**source, "chunk_id": f"{source['document_id']}_c{index}", "text": text})
            if start + max_words >= len(words): break
            start += max_words - overlap; index += 1
    return chunks

def build_graph() -> nx.MultiDiGraph:
    graph = nx.MultiDiGraph()
    if not CATALOG_PATH.exists():
        return graph
    with CATALOG_PATH.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        sid, team = row["service_id"], row["team_id"]
        graph.add_node(sid, kind="service", name=row["service_name"])
        graph.add_node(team, kind="team", name=row["team_name"])
        graph.add_edge(sid, team, relation="OWNED_BY", provenance=row["source_doc"])
        if row.get("depends_on"):
            for dep in row["depends_on"].split("|"):
                if dep:
                    graph.add_edge(sid, dep, relation="DEPENDS_ON", provenance=row["source_doc"])
    for doc in read_sources():
        if doc["source_type"] == "incident":
            match = re.search(r"INC-\d+", doc["text"])
            if match:
                iid = match.group(0); graph.add_node(iid, kind="incident", name=iid)
                for sid in re.findall(r"SVC-\d+", doc["text"]):
                    if sid in graph:
                        graph.add_edge(iid, sid, relation="AFFECTED", provenance=doc["document_id"])
    return graph

def save_graph(graph: nx.MultiDiGraph) -> None:
    payload = {"nodes": [{"id": n, **d} for n, d in graph.nodes(data=True)],
               "edges": [{"source": u, "target": v, **d} for u, v, d in graph.edges(data=True)]}
    GRAPH_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")

def ingest() -> tuple[list[dict], nx.MultiDiGraph]:
    DATA_DIR.mkdir(exist_ok=True)
    chunks = make_chunks(read_sources())
    graph = build_graph(); save_graph(graph)
    (DATA_DIR / "chunks.json").write_text(json.dumps(chunks, indent=2), encoding="utf-8")
    return chunks, graph

if __name__ == "__main__":
    chunks, graph = ingest()
    print(f"Ingested {len(chunks)} chunks; graph has {graph.number_of_nodes()} nodes and {graph.number_of_edges()} edges")
