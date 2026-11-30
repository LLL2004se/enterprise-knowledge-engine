
import sys
from pathlib import Path

# Add the project root to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import API_KEYS
import requests

BASE_URL = "https://enterprise-knowledge-engine-3mwj.onrender.com"

QUESTION = (
    "release exceptions customer data payment authorization "
    "identity controls written approval"
)

for role in ("engineer", "manager"):
    key = API_KEYS.get(role)

    if not key:
        print(f"{role.upper()}: API KEY MISSING")
        continue

    response = requests.post(
        f"{BASE_URL}/query",
        headers={"X-API-Key": key},
        json={
            "question": QUESTION,
            "top_k": 5,
            "use_graph": True,
        },
        timeout=120,
    )

    print(f"\nROLE: {role}")
    print("HTTP STATUS:", response.status_code)

    if response.status_code != 200:
        print("Request failed:", response.status_code)
        continue

    citations = [
        item.get("document_id", "")
        for item in response.json().get("citations", [])
    ]

    print("CITATIONS:", citations)

    if role == "engineer":
        leaked = any(doc.startswith("leadership_") for doc in citations)
        print("MANAGER DOCUMENT LEAK:", leaked)
