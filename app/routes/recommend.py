from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any

from app.services.recommendation_service import process_recommendation_pipeline

router = APIRouter(tags=["recommendations"])

class QueryRequest(BaseModel):
    query: str

@router.post("/recommend")
def recommend_endpoint(request: QueryRequest) -> Dict[str, Any]:
    """
    API endpoint for handling product recommendation requests.
    """
    try:
        response = process_recommendation_pipeline(request.query)
        return response
    except Exception as e:
        print(f"Pipeline Exception: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "primary_language": "EN",
                "recommendations": [],
                "summary_en": "I don't know. A system error occurred.",
                "summary_ar": "لا أعرف. حدث خطأ في النظام.",
                "confidence_score": 0.0,
                "uncertainty_reason": f"Internal Server Error: {str(e)}"
            }
        )
