from pydantic import BaseModel, Field
from typing import Optional, List

class Branch(BaseModel):
    company: str
    branch_name: Optional[str] = None
    address: str
    city: str
    source: str
    confidence_score: int = Field(default=1, ge=1, le=10)
    reasoning: Optional[str] = "Initial extraction"

class BranchList(BaseModel):
    branches: List[Branch]