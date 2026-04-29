import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")
if api_key and api_key.startswith('"') and api_key.endswith('"'):
    api_key = api_key[1:-1]

headers = {
    "Authorization": f"Bearer {api_key}",
    "HTTP-Referer": "http://localhost:8000",
    "Content-Type": "application/json"
}

models_to_test = [
    "google/gemini-2.5-flash",
    "google/gemini-2.0-flash-lite-preview-02-05:free",
    "google/gemini-2.0-flash-exp:free",
    "meta-llama/llama-3.1-8b-instruct:free"
]

for m in models_to_test:
    data = {"model": m, "messages": [{"role": "user", "content": "hello"}]}
    resp = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data)
    print(f"{m}: {resp.status_code}")
