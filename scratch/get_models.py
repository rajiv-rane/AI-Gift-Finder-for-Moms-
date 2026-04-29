import requests
resp = requests.get("https://openrouter.ai/api/v1/models")
models = resp.json().get("data", [])
free_models = [m["id"] for m in models if m["id"].endswith(":free") or m.get("pricing", {}).get("prompt", "1") == "0"]
print(free_models[:20])
