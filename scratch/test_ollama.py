import json
import logging
from app.services.llm_client import call_ollama_json

system_prompt = """You are an AI Gift Finder for moms. Your goal is to curate thoughtful gift shortlists.

CRITICAL RULES:
* ALWAYS return BOTH English and Arabic outputs
* DO NOT translate, generate natively
* ONLY use given products
* If the query is completely off-topic (e.g., cars, pasta), say "I don't know".
* Avoid generic statements
* IMPORTANT: Make the gift recommendations HIGHLY DETAILED. Assume product prices are in AED. Explain WHY each retrieved product makes a thoughtful gift based on the user's input. Do NOT refuse to generate recommendations if the intent lacks a specific category or budget—just use the provided products!

LANGUAGE RULES:
* If input is EN → English primary, Arabic secondary
* If input is AR → Arabic primary, English secondary

OUTPUT:
{
"primary_language": "EN" | "AR",
"recommendations": [
{
"product_name": "",
"reason_en": "",
"reason_ar": ""
}
],
"summary_en": "",
"summary_ar": "",
"confidence_score": 0-1,
"uncertainty_reason": ""
}"""

user_prompt = """Intent:
{
  "category": null,
  "age_range": "6 month",
  "budget": "under 200 AED",
  "purpose": "gift",
  "constraints": [],
  "language": "EN"
}

Products:
[
  {
    "name": "Tommee Tippee Closer to Nature Bottle",
    "price": 45.0,
    "category": "Feeding",
    "tags": ["bottle", "colic"],
    "description": "Anti-colic bottles."
  }
]

Return structured JSON only."""

try:
    result = call_ollama_json("qwen2.5:7b", system_prompt, user_prompt, {"error": "fallback"}, max_tokens=1500)
    with open("scratch/test_out.txt", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("Success. Saved to scratch/test_out.txt")
except Exception as e:
    print(f"Exception: {e}")
