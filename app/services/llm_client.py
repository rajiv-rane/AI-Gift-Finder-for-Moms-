import requests
import logging
import json
import re

# Configure readable logging for the terminal
logging.basicConfig(level=logging.INFO, format="%(asctime)s - OLLAMA - %(message)s")
logger = logging.getLogger(__name__)

def call_ollama(model: str, system_prompt: str, user_prompt: str, max_tokens: int = 300) -> str:
    """
    Calls a local Ollama model to generate a response.
    
    Args:
        model: The name of the Ollama model (e.g., 'llama3').
        system_prompt: System instructions for the model.
        user_prompt: The actual user query or input data.
        
    Returns:
        The generated text response from the model, or an empty string on error.
    """
    url = "http://localhost:11434/api/chat"
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.2,
            "num_predict": max_tokens
        }
    }
    
    # Structured, shortened logging
    short_sys = system_prompt[:150].replace('\n', ' ') + '...' if len(system_prompt) > 150 else system_prompt.replace('\n', ' ')
    short_usr = user_prompt[:150].replace('\n', ' ') + '...' if len(user_prompt) > 150 else user_prompt.replace('\n', ' ')
    
    logger.info("=" * 60)
    logger.info(f"[OLLAMA REQUEST] MODEL: {model}")
    logger.info(f"[SYS PROMPT]: {short_sys}")
    logger.info(f"[USR PROMPT]: {short_usr}")
    logger.info("-" * 60)
    
    try:
        # Increased timeout to 180s for slower hardware
        response = requests.post(url, json=payload, timeout=180.0)
        response.raise_for_status()
        
        data = response.json()
        content = data.get("message", {}).get("content", "")
        
        # Log the exact raw output
        logger.info(f"[RAW RESPONSE]: {content}")
        logger.info("=" * 60)
        
        return content
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error communicating with local Ollama API: {e}")
        raise RuntimeError(f"Ollama request failed: {e}")
    except Exception as e:
        logger.error(f"Unexpected error in call_ollama: {e}")
        raise RuntimeError(f"Unexpected Ollama error: {e}")

def parse_json_response(text: str) -> dict:
    """
    Robustly parses JSON from an LLM response string.
    """
    try:
        return json.loads(text)
    except Exception:
        pass
        
    try:
        # Look for a JSON block within the text using regex
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
    except Exception as e:
        logger.error(f"Regex JSON parsing failed: {e}")
        
    return None

def call_ollama_json(model: str, system_prompt: str, user_prompt: str, fallback_response: dict = None, max_tokens: int = 300) -> dict:
    """
    Calls Ollama and enforces a JSON response, automatically retrying and repairing on failure.
    Maximum 2 retries (3 total attempts).
    """
    if fallback_response is None:
        fallback_response = {}

    # Attempt 1: Normal call
    logger.info(f"[ATTEMPT 1/3] Calling Ollama with {model}...")
    content = call_ollama(model, system_prompt, user_prompt, max_tokens)
    parsed = parse_json_response(content)
    if parsed is not None:
        logger.info(f"[PARSED JSON SUCCESS]: {json.dumps(parsed, ensure_ascii=False)[:200]}...")
        return parsed

    # Attempt 2: Retry with exact same prompt
    logger.warning("[ATTEMPT 2/3] Parsing failed. Retrying with same prompt.")
    content2 = call_ollama(model, system_prompt, user_prompt, max_tokens)
    parsed2 = parse_json_response(content2)
    if parsed2 is not None:
        logger.info(f"[PARSED JSON SUCCESS]: {json.dumps(parsed2, ensure_ascii=False)[:200]}...")
        return parsed2

    # Attempt 3: Repair prompt
    logger.warning("[ATTEMPT 3/3] Parsing failed again. Injecting Repair Prompt.")
    repair_prompt = f"""Your previous output was invalid JSON:
{content2}

Fix this output to valid JSON. Remove invalid text. Do not add new information. Return only JSON."""

    content3 = call_ollama(model, system_prompt, repair_prompt, max_tokens)
    parsed3 = parse_json_response(content3)
    if parsed3 is not None:
        logger.info(f"[PARSED JSON SUCCESS]: {json.dumps(parsed3, ensure_ascii=False)[:200]}...")
        return parsed3

    # All attempts failed
    logger.error("[FAILURE] All 3 JSON parsing attempts failed. Returning fallback.")
    return fallback_response
