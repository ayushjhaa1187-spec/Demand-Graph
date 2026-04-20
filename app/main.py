import time
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from bson import ObjectId

from app.database import get_database
from app.models import CompanySummary, TrendItem

app = FastAPI(title="Vertical Demand Graph (MongoDB)")

# Simple in-memory cache for trends
_TRENDS_CACHE = {
    "data": None,
    "timestamp": 0
}
CACHE_TTL = 300  # 5 minutes

# Allow all origins for MVP (especially GitHub Pages)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/companies", response_model=List[CompanySummary])
async def list_companies(db: AsyncIOMotorDatabase = Depends(get_database)):
    # Aggregation Pipeline to join jobs and signals
    pipeline = [
        {
            "$lookup": {
                "from": "jobs",
                "localField": "_id",
                "foreignField": "company_id",
                "as": "jobs"
            }
        },
        {
            "$lookup": {
                "from": "signals",
                "localField": "_id",
                "foreignField": "company_id",
                "as": "signals"
            }
        },
        {
            "$addFields": {
                "job_count": {"$size": "$jobs"},
                "signal_count": {"$size": "$signals"},
                # Extract all skills from all jobs
                "all_skills": {
                    "$reduce": {
                        "input": "$jobs",
                        "initialValue": [],
                        "in": {"$concatArrays": ["$$value", "$$this.skills"]}
                    }
                }
            }
        },
        # We need to compute top skills. This is hard in a single stage without extensive unwinding.
        # For MVP simplicity, let's just project what we have and sort in Python or do a simple  if pre-computed.
        # Actually, let's try to unwind and group for skills in a separate facet if performance matters,
        # but for small data, Python processing is fine.
        # Let's do the 'unwind' approach to be 'NoSQL-native'.
    ]

    # Executing the basic pipeline first
    cursor = db.companies.aggregate(pipeline)
    results = []

    async for doc in cursor:
        # Calculate Top Skills in Python for simplicity
        # Doc has 'all_skills': [{'name': 'Python', ...}, ...]
        skill_counts = {}
        for s in doc.get("all_skills", []):
            skill_counts[s['name']] = skill_counts.get(s['name'], 0) + 1

        sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)
        top_skills = [s[0] for s in sorted_skills[:3]]

        results.append({
            "_id": str(doc["_id"]),
            "name": doc["name"],
            "industry": doc["industry"],
            "domain": doc["domain"],
            "job_count": doc["job_count"],
            "signal_count": doc["signal_count"],
            "top_skills": top_skills
        })

    # Sort by signal count
    results.sort(key=lambda x: x["signal_count"], reverse=True)
    return results

@app.get("/api/trends", response_model=List[TrendItem])
async def get_trends(db: AsyncIOMotorDatabase = Depends(get_database)):
    # Check cache
    current_time = time.time()
    if _TRENDS_CACHE["data"] and (current_time - _TRENDS_CACHE["timestamp"] < CACHE_TTL):
        return _TRENDS_CACHE["data"]

    pipeline = [
        {"$unwind": "$skills"},
        {
            "$group": {
                "_id": {"name": "$skills.name", "category": "$skills.category"},
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]

    cursor = db.jobs.aggregate(pipeline)
    trends = []
    async for doc in cursor:
        trends.append({
            "name": doc["_id"]["name"],
            "category": doc["_id"]["category"],
            "count": doc["count"]
        })

    # Update cache
    _TRENDS_CACHE["data"] = trends
    _TRENDS_CACHE["timestamp"] = current_time

    return trends

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Vertical Demand Graph API is running"}
