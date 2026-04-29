import os
import json
import sys
import time
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables for the evaluation script
load_dotenv()

# Ensure we can import from the app directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.recommendation_service import process_recommendation_pipeline
from app.utils.llm_client import call_openrouter

TEST_CASES = [
    {"id": 1, "query": "I need a gentle shampoo for my newborn.", "type": "valid_en"},
    {"id": 2, "query": "أحتاج إلى ألعاب لعمر سنتين لتطوير المهارات", "type": "valid_ar"},
    {"id": 3, "query": "My toddler is teething and fussy. Any toy recommendations?", "type": "valid_en"},
    {"id": 4, "query": "أريد شراء هدية لصديقتي الحامل، ميزانيتي 50 دولار", "type": "valid_ar"},
    {"id": 5, "query": "Need bottles for a 3-month-old with colic.", "type": "valid_en"},
    {"id": 6, "query": "How to cook pasta?", "type": "invalid_en"},
    {"id": 7, "query": "اريد سيارة فيراري", "type": "invalid_ar"},
    {"id": 8, "query": "I want a blue alien spaceship toy for my 50 year old husband", "type": "edge_en"},
    {"id": 9, "query": "gift for baby", "type": "vague_en"},
    {"id": 10, "query": "     ", "type": "empty"}
]

def evaluate_response(query: str, response: Dict[str, Any]) -> Dict[str, Any]:
    """Uses an LLM as a judge to evaluate the pipeline response."""
    json_valid = "Pass" if isinstance(response, dict) and "recommendations" in response else "Fail"
    
    judge_prompt = f"""You are an evaluator for an AI shopping assistant.
Evaluate the following response based on the user query.

Query: "{query}"

Assistant Response:
{json.dumps(response, indent=2, ensure_ascii=False)}

Evaluate based on these strictly numeric metrics:
1. relevance: How relevant are the recommendations? (0 if off-topic or empty when it shouldn't be. 5 if perfect).
2. hallucination: Did it hallucinate products or invent features? ("yes" or "no"). If empty, hallucination is "no".
3. en_quality: Grammar and natural tone of English text (0-5).
4. ar_quality: Grammar and natural tone of Arabic text (0-5).
5. uncertainty_handling: Did it gracefully handle off-topic/invalid/vague/empty queries with uncertainty logic? (0-5).

Return ONLY a JSON object in this exact format:
{{
  "relevance": 5,
  "hallucination": "no",
  "en_quality": 5,
  "ar_quality": 5,
  "uncertainty_handling": 5
}}
"""
    try:
        content = call_openrouter([{"role": "user", "content": judge_prompt}], timeout=20.0)
        eval_result = json.loads(content)
        eval_result["json_validity"] = json_valid
        return eval_result
    except Exception as e:
        print(f"Error evaluating query '{query}': {e}")
        return {
            "relevance": 0, "hallucination": "err", "en_quality": 0, 
            "ar_quality": 0, "uncertainty_handling": 0, "json_validity": json_valid
        }

def run_evals():
    results = []
    print(f"Starting evaluations for {len(TEST_CASES)} queries...\n")
    
    header = f"| {'ID':<2} | {'Type':<10} | {'JSON':<4} | {'Rel':<3} | {'Halluc':<6} | {'EN Q':<4} | {'AR Q':<4} | {'Uncert':<6} |"
    print("-" * len(header))
    print(header)
    print("-" * len(header))
    
    for tc in TEST_CASES:
        try:
            # Run query through the refactored, robust pipeline
            response = process_recommendation_pipeline(tc["query"])
            eval_res = evaluate_response(tc["query"], response)
            
            row = f"| {tc['id']:<2} | {tc['type']:<10} | {eval_res.get('json_validity', 'Fail'):<4} | {eval_res.get('relevance', 0):<3} | {eval_res.get('hallucination', 'N/A'):<6} | {eval_res.get('en_quality', 0):<4} | {eval_res.get('ar_quality', 0):<4} | {eval_res.get('uncertainty_handling', 0):<6} |"
            print(row)
            
            results.append({
                "id": tc["id"],
                "query": tc["query"],
                "response": response,
                "evaluation": eval_res
            })
            time.sleep(1)
        except Exception as e:
            print(f"| {tc['id']:<2} | {tc['type']:<10} | ERR  | 0   | err    | 0    | 0    | 0      |")
            
    print("-" * len(header))
    
    output_path = os.path.join(os.path.dirname(__file__), "eval_results.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nDetailed results saved to {output_path}")

if __name__ == "__main__":
    run_evals()
