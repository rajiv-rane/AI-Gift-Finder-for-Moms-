from pydantic import BaseModel
from typing import List, Optional

class ProductRecommendation(BaseModel):
    product_name: str
    reason_en: str
    reason_ar: str

class RecommendationRequest(BaseModel):
    query: str
    language: str

class RecommendationResponse(BaseModel):
    primary_language: str
    recommendations: List[ProductRecommendation]
    summary_en: str
    summary_ar: str
    confidence_score: float
    uncertainty_reason: Optional[str] = None
