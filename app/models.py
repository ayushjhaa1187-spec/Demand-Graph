from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

# Helper for ObjectId (since Mongo uses them)
# Pydantic V2 style

class Skill(BaseModel):
    name: str
    category: str

class Company(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    name: str
    domain: str
    industry: str

    # We will compute job_count/signal_count dynamically

    model_config = ConfigDict(populate_by_name=True)

class JobPost(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    company_id: str # Reference to Company _id
    title: str
    description: str
    url: str
    posted_date: datetime = Field(default_factory=datetime.utcnow)
    skills: List[Skill] = []

    model_config = ConfigDict(populate_by_name=True)

class DemandSignal(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    company_id: str # Reference to Company _id
    signal_type: str
    description: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = ConfigDict(populate_by_name=True)

# API Response Models

class CompanySummary(BaseModel):
    id: str = Field(..., alias="_id")
    name: str
    industry: str
    domain: str
    job_count: int = 0
    signal_count: int = 0
    top_skills: List[str] = []

    model_config = ConfigDict(populate_by_name=True)

class TrendItem(BaseModel):
    name: str
    category: str
    count: int
