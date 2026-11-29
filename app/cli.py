import argparse, json
from app.retrieval import KnowledgeEngine
p=argparse.ArgumentParser(description="Ask the enterprise knowledge engine")
p.add_argument("question");p.add_argument("--role",choices=["engineer","manager"],default="engineer")
p.add_argument("--no-graph",action="store_true");args=p.parse_args()
result=KnowledgeEngine().query(args.question,args.role,use_graph=not args.no_graph)
print(json.dumps(result,indent=2))
