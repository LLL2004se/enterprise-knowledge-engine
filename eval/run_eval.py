"""Compare BM25, dense and RRF hybrid retrieval on the fixed held-out split."""
import csv, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from app.retrieval import KnowledgeEngine
engine=KnowledgeEngine()
rows=list(csv.DictReader((ROOT/"eval"/"questions.csv").open(encoding="utf-8")))[30:]
strategies=("bm25","semantic","hybrid")
results={name:[] for name in strategies}
for row in rows:
    expected=row["expected_document_id"]
    for strategy in strategies:
        chunks,_,_,_=engine._rank(row["question"],row["role"],False,5,strategy)
        results[strategy].append((expected,[c["document_id"] for c in chunks]))
summary={}
for name,items in results.items():
    answerable=[x for x in items if x[0]]
    hits=[x for x in answerable if x[0] in x[1]]
    rr=[1/(rank.index(expected)+1) if expected in rank else 0 for expected,rank in answerable]
    summary[name]={"recall_at_5":round(len(hits)/len(answerable),4) if answerable else 0,
        "mrr":round(sum(rr)/len(rr),4) if rr else 0,"answerable":len(answerable),"unanswerable":len(items)-len(answerable)}
out={"split":"held-out rows 31-60","embedding_backend":engine.embedding_backend,"metrics":summary,
     "note":"Small synthetic benchmark. These metrics are descriptive; inspect failure cases and do not treat them as production guarantees."}
(ROOT/"eval"/"latest_results.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps(out,indent=2))
