from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class AttributeIn(BaseModel):
    name: str
    owner: str
    definition: str
    sensitivity: str = Field(pattern="^(PII|NON_PII)$")
    sla: str

class AttributeOut(BaseModel):
    name: str
    owner: str
    definition: str
    sensitivity: str
    sla: str

class ProfileResponse(BaseModel):
    user_id: str
    attributes: Dict[str, Any]
    freshness: Dict[str, str]
    pii_masked: bool
    attribution: Dict[str, str]
