import json
from typing import Dict, Any
from pydantic import ValidationError

from app.models.intent_schema import IntentSchema
from app.services.llm_client import call_ollama
from config.settings import INTENT_MODEL

def extract_intent(query: str) -> Dict[str, Any]:
    """
    Extracts structured shopping intent from a user query.
    Implements a single-pass retry logic if initial Pydantic validation fails.
    """
    system_prompt = """You are an AI system that extracts structured shopping intent from user queries, specifically focusing on finding thoughtful gifts for moms and babies.

Rules:
* Do NOT hallucinate
* Return null if unknown
* Support English and Arabic
* Detect dominant language

Schema:
{
"category": string | null,
"age_range": string | null,
"budget": string | null,
"purpose": string | null,
"constraints": string[] | null,
"language": "EN" | "AR"
}"""

    user_prompt = f"""Extract structured intent from:
"{query}"

Return ONLY valid JSON."""

    print(f"DEBUG: Extracting intent for query: '{query}'")
    
    content = call_ollama(INTENT_MODEL, system_prompt, user_prompt, max_tokens=150)
    
    if not content:
        print("DEBUG: API call failed or returned empty during intent extraction.")
        return IntentSchema().model_dump()
        
    print(f"DEBUG: Initial Ollama Response:\n{content}")
        
    try:
        parsed_json = json.loads(content)
        return IntentSchema(**parsed_json).model_dump()
    except (json.JSONDecodeError, ValidationError) as e:
        print(f"DEBUG: Validation failed on first attempt: {e}")
        
        repair_user_prompt = f"""Original task: Extract structured intent from "{query}"
Your previous invalid response was:
{content}

Fix this JSON to match the schema exactly.
Replace unknown values with null.
Do not hallucinate.

Return ONLY clean validated JSON."""
        
        retry_content = call_ollama(INTENT_MODEL, system_prompt, repair_user_prompt, max_tokens=150)
        print(f"DEBUG: Retry Ollama Response:\n{retry_content}")
        
        try:
            retry_json = json.loads(retry_content)
            return IntentSchema(**retry_json).model_dump()
        except Exception as retry_e:
            print(f"DEBUG: Intent retry failed: {retry_e}")
            return IntentSchema().model_dump()
