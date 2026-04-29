from typing import Dict, Any

from app.services.intent_extractor import extract_intent
from app.services.retriever import retrieve_products
from app.services.generator import generate_recommendations

def process_recommendation_pipeline(query: str) -> Dict[str, Any]:
    """
    Orchestrates the full end-to-end recommendation pipeline.
    1. Extracts intent from the raw query.
    2. Retrieves semantically relevant products.
    3. Generates the final dual-language response via the LLM.
    """
    # 1. Extract intent
    intent = extract_intent(query)
    
    # 2. Retrieve products based on parsed intent
    products = retrieve_products(intent)
    
    # 3. Generate final recommendations
    response = generate_recommendations(intent, products)
    
    return response
