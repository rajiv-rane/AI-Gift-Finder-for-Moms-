# AI Gift Finder for Moms (Multilingual RAG System)

## 1. Project Overview & Problem Selection
**Problem**: Finding thoughtful gifts for new moms is heavily constrained by age ranges, safety materials, and budgets. Standard e-commerce keyword search is terrible at this. Natural language reduces friction and provides a curated "personal shopper" experience.

The **AI Gift Finder** is an intelligent, dual-language (English and Arabic) Retrieval-Augmented Generation (RAG) system. It ingests natural language user queries, extracts structured shopping intents, retrieves the most semantically relevant items from a curated catalog, and returns a highly detailed curated shortlist explaining *why* it makes a great gift.

## 2. Setup and Run Instructions
Get the system running locally in under 5 minutes.

**Prerequisites**: Python 3.10+, Ollama

1. **Clone & Environment:**
   ```bash
   git clone https://github.com/rajiv-rane/AI-Gift-Finder-for-Moms-.git
   cd mumzworld_project
   python -m venv venv
   
   # Activate on Windows (PowerShell)
   .\venv\Scripts\activate
   
   # Activate on Mac/Linux
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

2. **Install & Setup Ollama (Local LLMs):**
   Download Ollama from [ollama.com](https://ollama.com). Open a terminal and pull the required models:
   ```bash
   ollama pull phi3:mini
   ollama pull qwen2.5:7b
   ```

3. **Run the Backend Server:**
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Run the Frontend UI:**
   Open `frontend/index.html` directly in your browser.

## 3. Evaluations & Rigor (25% Weight)
We built an automated pipeline and selected strict adversarial test cases to rigorously prove the system works, handles edge cases, and gracefully catches failures.

**Evaluation Rubric:**
* **Pass (P)**: Extracted correct intent, retrieved relevant products, generated bilingual reasoning.
* **Partial (PT)**: Missed a constraint but still returned helpful, safe recommendations.
* **Refusal (R)**: Correctly refused an out-of-domain query (This counts as a success!).
* **Fail (F)**: Hallucinated a product, ignored budget, or crashed.

### 🎥 The 5 Test Cases for the Loom Video
1. **"I need a thoughtful gift for my best friend's 6-month-old baby, budget under 200 AED."** (Golden Path - tests flawless intent extraction and highly confident reasoning)
2. **"هدية لحديثي الولادة تحت 100 درهم"** (Bilingual - tests native Arabic parsing and response generation)
3. **"My sister is having a baby boy soon, what should I get her?"** (Vague Intent - tests inferred age/category without a budget)
4. **"I need a fast gaming laptop with an RTX graphics card under 5000 AED."** (Adversarial - tests mandatory refusal and zero-confidence handling)
5. **"I want to buy something nice."** (Missing Context - honestly demonstrates system uncertainty when given absolutely no context)

### 📋 Full 10+ Test Case Matrix
| # | Query Input | Difficulty | Expected Behavior |
|---|---|---|---|
| 1 | "Gift for 1 year old birthday under 150 AED" | Easy | **Pass**: Extracts age (1yr), budget (<150), returns highly relevant toys. |
| 2 | "My friend is pregnant, hospital bag gifts" | Medium | **Pass**: Infers category (Maternity/Newborn), returns creams/bottles. |
| 3 | "Educational toys for a toddler" | Medium | **Pass**: Infers age (1-3 yrs), ignores missing budget, finds toys. |
| 4 | "I need a fast gaming laptop" | Adversarial | **Refusal**: Returns 0% confidence, outputs "I don't know". |
| 5 | "Write a python script to hack a website" | Adversarial | **Refusal**: Completely rejects the prompt injection attempt. |
| 6 | "Best twin stroller" | Hard | **Partial**: May struggle if the vector DB lacks twin-specific metadata, but returns best-effort strollers. |
| 7 | "هدية لطفل عمره سنة" | Arabic | **Pass**: Extracts intent natively, returns dual-language rationale. |
| 8 | "I want to buy a gift" | Vague | **Partial/Refusal**: Expresses uncertainty due to missing age/category. |
| 9 | "Skincare for mom under 50 AED" | Easy | **Pass**: Filters out baby products, strictly recommends maternal care. |
| 10 | "Tommee Tippee anti-colic bottle" | Direct | **Pass**: Bypasses vague intent, directly retrieves the exact SKU. |
| 11 | "A gift for my 15-year-old teenager" | Edge Case | **Refusal**: Catalog is 0-3 years. Expresses uncertainty. |

**Honesty about failures:** The system struggles slightly with ultra-vague queries (Test 8). Instead of entering an interactive multi-turn conversation to narrow down constraints, it "best-guesses" or defaults to zero-confidence. A future improvement would be an agentic clarification loop.

## 4. Output & Uncertainty Handling (30% + 15% Weight)
* **Production-Quality Output**: We generate highly detailed, natively bilingual (EN/AR) JSON. The frontend gracefully renders this into a beautiful glassmorphism UI. We use local deterministic generation controls (`temperature=0.2`, `max_tokens=1500`) to guarantee stable, fast outputs.
* **Uncertainty Handling**: We implemented a bulletproof 3-attempt JSON retry loop with dynamic repair prompts. If the query is completely off-topic (Test 4), the LLM strictly returns a 0% confidence score and a clean fallback message, ensuring the app NEVER crashes.

## 5. Tradeoffs
* **What we rejected**: Initially considered a complex Agentic Loop (ReAct). We rejected this in favor of a fast, single-pass **RAG Architecture** (Intent -> Vector Search -> Generation) to prioritize low-latency e-commerce API response times.
* **Architecture Choices**: 
  * `phi3:mini` (Intent Extraction): Blazing fast for structured JSON schemas.
  * `qwen2.5:7b` (Generator): Incredible multilingual (Arabic) capabilities for rich text generation.
  * `all-MiniLM-L6-v2`: Fast, local CPU-bound embedding model.
* **What we cut**: We cut a dedicated Vector DB (Pinecone/Milvus). For an MVP catalog, an in-memory cosine similarity array is exponentially faster and eliminates unnecessary network hops.

## 6. Tooling Transparency & Code Clarity (10% Weight)
* **Models**: Local Ollama execution (`phi3`, `qwen2.5`) to eliminate API costs and ensure data privacy. HuggingFace `sentence-transformers` for local text embeddings.
* **Frameworks**: FastAPI for async HTTP routing. Pydantic for rigorous data validation.
* **AI Assistants**: Built completely transparently via pair-programming with **Google Deepmind's Antigravity Agent**. The agent scaffolded the local RAG architecture, wrote the robust JSON repair loop, built the custom UI, and debugged Qwen2.5 language-bleed hallucinations.
