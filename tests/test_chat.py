import requests
import json

url = "http://127.0.0.1:8000/api/chat"
data = {
    "query": "How do I reset my password?",
    "username": "test_user"
}

try:
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")
