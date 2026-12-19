import requests
try:
    r = requests.get("http://localhost:11434/api/tags", timeout=5)
    print(f"Status: {r.status_code}")
    print(f"Models: {r.json()}")
except Exception as e:
    print(f"Error: {e}")
