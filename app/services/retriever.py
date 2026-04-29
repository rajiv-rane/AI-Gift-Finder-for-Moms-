import json
import os
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer, util

# Define path to products data
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'products.json')

# Load the model
# Using a small, fast model ideal for basic semantic search
model = SentenceTransformer('all-MiniLM-L6-v2')

_products_cache = []
_embeddings_cache = None

def _load_products():
    global _products_cache, _embeddings_cache
    if not _products_cache:
        
        try:
            with open(DATA_PATH, 'r', encoding='utf-8') as f:
                _products_cache = json.load(f)
            
            # Create text representations for embedding
            texts = [
                f"{p['name']} - Category: {p['category']}. Description: {p['description']} Tags: {', '.join(p['tags'])}"
                for p in _products_cache
            ]
            _embeddings_cache = model.encode(texts, convert_to_tensor=True)
        except Exception as e:
            print(f"Error loading products or creating embeddings: {e}")
            _products_cache = []

def retrieve_products(intent: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Retrieve top 5 relevant products based on the parsed intent.
    Filters by category if provided, and ranks by semantic similarity.
    """
    _load_products()
    
    if not _products_cache or _embeddings_cache is None:
        return []

    # 1. Filter by category
    category_filter = intent.get("category")
    filtered_indices = []
    
    for idx, product in enumerate(_products_cache):
        if category_filter:
            # Simple substring matching for category (two-way match)
            prod_cat = product["category"].lower()
            int_cat = category_filter.lower()
            if int_cat in prod_cat or prod_cat in int_cat:
                filtered_indices.append(idx)
        else:
            filtered_indices.append(idx)
            
    # If category filter is too strict and removes everything, fallback to all products
    if not filtered_indices:
        filtered_indices = list(range(len(_products_cache)))

    # 2. Build semantic query from intent
    query_parts = []
    if intent.get("category"): query_parts.append(f"Category: {intent['category']}")
    if intent.get("purpose"): query_parts.append(intent["purpose"])
    if intent.get("age_range"): query_parts.append(f"For age: {intent['age_range']}")
    if intent.get("budget"): query_parts.append(f"Budget: {intent['budget']}")
    if intent.get("constraints"): query_parts.extend(intent["constraints"])
        
    query_text = " ".join(query_parts)
    
    # If no intent features exist, just return the first 5 from the filtered list
    if not query_text.strip():
        return [_products_cache[i] for i in filtered_indices[:5]]

    # 3. Compute cosine similarity
    query_embedding = model.encode(query_text, convert_to_tensor=True)
    
    # Get embeddings only for the filtered indices
    filtered_embeddings = _embeddings_cache[filtered_indices]
    
    cos_scores = util.cos_sim(query_embedding, filtered_embeddings)[0]
    
    # Pair the scores with the original indices
    score_idx_pairs = [
        (score.item(), filtered_indices[i]) 
        for i, score in enumerate(cos_scores)
    ]
    
    # Sort by highest score first
    score_idx_pairs.sort(key=lambda x: x[0], reverse=True)
    
    # Return top 5 products
    top_5 = []
    for score, idx in score_idx_pairs[:5]:
        top_5.append(_products_cache[idx])
        
    return top_5
