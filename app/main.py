from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.database import SessionLocal, engine
from app.models import Company, JobPost, Skill, JobSkill, DemandSignal

app = FastAPI(title="Vertical Demand Graph")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Pydantic Schemas ---

class SkillSchema(BaseModel):
    name: str
    category: str
    count: Optional[int] = None # For aggregations

    class Config:
        from_attributes = True

class SignalSchema(BaseModel):
    signal_type: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True

class CompanySummary(BaseModel):
    id: int
    name: str
    industry: str
    domain: str
    job_count: int
    signal_count: int
    top_skills: List[str] = []

    class Config:
        from_attributes = True

class CompanyDetail(CompanySummary):
    signals: List[SignalSchema]
    recent_jobs: List[dict] # simplified

# --- Endpoints ---

@app.get("/api/companies", response_model=List[CompanySummary])
def list_companies(db: Session = Depends(get_db)):
    companies = db.query(Company).all()
    results = []

    for c in companies:
        job_count = db.query(JobPost).filter(JobPost.company_id == c.id).count()
        signal_count = db.query(DemandSignal).filter(DemandSignal.company_id == c.id).count()

        # Get top 3 skills for this company
        top_skills = (
            db.query(Skill.name, func.count(JobSkill.id).label('count'))
            .join(JobSkill).join(JobPost)
            .filter(JobPost.company_id == c.id)
            .group_by(Skill.name)
            .order_by(desc('count'))
            .limit(3)
            .all()
        )

        results.append({
            "id": c.id,
            "name": c.name,
            "industry": c.industry,
            "domain": c.domain,
            "job_count": job_count,
            "signal_count": signal_count,
            "top_skills": [s[0] for s in top_skills]
        })

    # Sort by signal count (hottest companies first)
    results.sort(key=lambda x: x["signal_count"], reverse=True)
    return results

@app.get("/api/trends")
def get_trends(db: Session = Depends(get_db)):
    # Aggregate demand for skills across all jobs
    trends = (
        db.query(Skill.name, Skill.category, func.count(JobSkill.id).label('count'))
        .join(JobSkill)
        .group_by(Skill.name, Skill.category)
        .order_by(desc('count'))
        .limit(10)
        .all()
    )

    return [{"name": t[0], "category": t[1], "count": t[2]} for t in trends]

# Mount static files (will be created in next step)
app.mount("/", StaticFiles(directory="app/static", html=True), name="static")
