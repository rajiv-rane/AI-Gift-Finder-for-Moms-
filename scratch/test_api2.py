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

data = {
    "model": "google/gemini-2.0-flash-lite-preview-02-05:free",
    "messages": [{"role": "user", "content": "hello"}],
    "response_format": {"type": "json_object"}
}
resp = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data)
print(f"Status: {resp.status_code}")
print(resp.text)

data2 = {
    "model": "google/gemma-2-9b-it:free",
    "messages": [{"role": "user", "content": "hello"}],
}
resp2 = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data2)
print(f"Status 2: {resp2.status_code}")
print(resp2.text)
