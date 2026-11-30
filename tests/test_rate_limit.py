
import requests
import time

BASE_URL = "https://enterprise-knowledge-engine-3mwj.onrender.com"

payload = {
    "question": "What is SVC-002?",
    "top_k": 5,
    "use_graph": False,
}

print("Starting production rate-limit test...")

for i in range(1, 13):
    try:
        response = requests.post(
            f"{BASE_URL}/demo/query",
            json=payload,
            timeout=120,
        )
        print(f"Request {i}: HTTP {response.status_code}")
    except requests.RequestException as error:
        print(f"Request {i}: ERROR - {error}")

    time.sleep(0.5)
