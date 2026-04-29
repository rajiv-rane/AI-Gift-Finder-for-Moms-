import requests

resp = requests.post("http://127.0.0.1:8000/api/v1/recommend", json={"query": "gift for 6 month baby"})
print(resp.status_code)
print(resp.json())
