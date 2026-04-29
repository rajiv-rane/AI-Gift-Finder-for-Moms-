import json
from typing import Dict, Any, List

from app.services.llm_client import call_ollama_json
from config.settings import GENERATOR_MODEL

def generate_recommendations(intent: Dict[str, Any], products: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generates tailored, dual-language product recommendations based on intent and retrieved products.
    """
    system_prompt = """You are an AI Gift Finder for moms. Your goal is to curate thoughtful gift shortlists.

CRITICAL RULES:
* ALWAYS return BOTH English and Arabic outputs
* DO NOT translate, generate natively
* ONLY use given products
* If the query is completely off-topic (e.g., cars, pasta), say "I don't know".
* Avoid generic statements
* IMPORTANT: Make the gift recommendations HIGHLY DETAILED. Assume product prices are in AED. Explain WHY each retrieved product makes a thoughtful gift based on the user's input. Do NOT refuse to generate recommendations if the intent lacks a specific category or budget—just use the provided products!

LANGUAGE RULES:
* STRICTLY use ONLY English and Arabic.
* ABSOLUTELY NO CHINESE CHARACTERS (禁止使用中文). NO MARKDOWN BLOCKS.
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

    # Format inputs robustly
    intent_json = json.dumps(intent or {}, indent=2, ensure_ascii=False)
    # Trim unnecessary data to save context window and speed up inference
    trimmed_products = [
        {"name": p.get("name"), "price": p.get("price"), "category": p.get("category"), "tags": p.get("tags"), "description": p.get("description", "")[:100] + "..."}
        for p in (products or [])
    ]
    products_json = json.dumps(trimmed_products, indent=2, ensure_ascii=False)
    
    user_prompt = f"""Intent:
{intent_json}

Products:
{products_json}

Return structured JSON only."""
    
    primary_lang = intent.get("language", "EN") if intent else "EN"
    fallback_response = {
        "primary_language": primary_lang,
        "recommendations": [],
        "summary_en": "I couldn't generate a reliable recommendation.",
        "summary_ar": "لم أتمكن من إنشاء توصيات موثوقة.",
        "confidence_score": 0.0,
        "uncertainty_reason": "Model output invalid or unparseable"
    }
    
    try:
        return call_ollama_json(GENERATOR_MODEL, system_prompt, user_prompt, fallback_response, max_tokens=1500)
        
    except Exception as e:
        print(f"Critical error in generator pipeline: {e}")
        return fallback_response
