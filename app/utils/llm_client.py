import os
import requests
from typing import List, Dict, Any
from dotenv import load_dotenv

# Force reload of .env variables, overriding any cached terminal variables
load_dotenv(override=True)

def call_openrouter(messages: List[Dict[str, str]], timeout: float = 15.0) -> str:
    """
    Shared utility to call the OpenRouter API.
    
    Args:
        messages: List of message dictionaries containing 'role' and 'content'.
        timeout: Network request timeout in seconds.
        
    Returns:
        The content string extracted from the LLM response.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")

    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Mumzworld AI Assistant",
        "Content-Type": "application/json"
    }

    data = {
        "model": model,
        "messages": messages,
        "response_format": {"type": "json_object"}
    }

    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers=headers,
        json=data,
        timeout=timeout
    )
    response.raise_for_status()
    result = response.json()
    return result["choices"][0]["message"]["content"]
