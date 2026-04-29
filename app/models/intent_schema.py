from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class IntentSchema(BaseModel):
    category: Optional[str] = Field(default=None, min_length=1)
    age_range: Optional[str] = Field(default=None, min_length=1)
    budget: Optional[str] = Field(default=None, min_length=1)
    purpose: Optional[str] = Field(default=None, min_length=1)
    constraints: Optional[List[str]] = None
    language: Optional[Literal["EN", "AR"]] = None
