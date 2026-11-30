
import requests

BASE_URL = "https://enterprise-knowledge-engine-3mwj.onrender.com"

response = requests.post(
    f"{BASE_URL}/demo/query",
    json={
        "question": (
            "release exceptions customer data payment authorization "
            "identity controls written approval"
        ),
        "role": "manager",
        "top_k": 10,
        "use_graph": True,
    },
    timeout=120,
)

print("HTTP STATUS:", response.status_code)

if response.status_code == 200:
    citations = [
        item.get("document_id", "")
        for item in response.json().get("citations", [])
    ]

    print("CITATIONS:", citations)
    print(
        "MANAGER DOCUMENT LEAK:",
        any(doc.startswith("leadership_") for doc in citations),
    )
else:
    print("RESPONSE:", response.text)
