from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from bson import ObjectId

from app.database import get_database
from app.models import CompanySummary, TrendItem

app = FastAPI(title="Vertical Demand Graph (MongoDB)")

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
    # Aggregation Pipeline to join jobs and signals, and compute top skills database-side
    pipeline = [
        # 1. Lookup Jobs
        {
            "$lookup": {
                "from": "jobs",
                "localField": "_id",
                "foreignField": "company_id",
                "as": "jobs"
            }
        },
        # 2. Lookup Signals
        {
            "$lookup": {
                "from": "signals",
                "localField": "_id",
                "foreignField": "company_id",
                "as": "signals"
            }
        },
        # 3. Add counts and flatten skills
        {
            "$addFields": {
                "job_count": {"$size": "$jobs"},
                "signal_count": {"$size": "$signals"},
                "skills_flat": {
                    "$reduce": {
                        "input": "$jobs",
                        "initialValue": [],
                        "in": {"$concatArrays": ["$$value", "$$this.skills"]}
                    }
                }
            }
        },
        # 4. Project just what we need
        {
            "$project": {
                "name": 1, "industry": 1, "domain": 1,
                "job_count": 1, "signal_count": 1,
                "skills": "$skills_flat"
            }
        },
        # 5. Unwind skills
        {
            "$unwind": {
                "path": "$skills",
                "preserveNullAndEmptyArrays": True
            }
        },
        # 6. Group by Company+Skill to count
        {
            "$group": {
                "_id": {
                    "company_id": "$_id",
                    "skill_name": "$skills.name"
                },
                "count": {"$sum": 1},
                "doc": {"$first": "$$ROOT"}
            }
        },
        # 7. Sort by Count Descending
        {
            "$sort": {"count": -1}
        },
        # 8. Group by Company to get Top Skills
        {
            "$group": {
                "_id": "$_id.company_id",
                "all_top_skills": {"$push": "$_id.skill_name"},
                "name": {"$first": "$doc.name"},
                "industry": {"$first": "$doc.industry"},
                "domain": {"$first": "$doc.domain"},
                "job_count": {"$first": "$doc.job_count"},
                "signal_count": {"$first": "$doc.signal_count"}
            }
        },
        # 9. Slice top 3 and final sort
        {
            "$addFields": {
                "top_skills": {
                    "$slice": [
                        {
                            "$filter": {
                                "input": "$all_top_skills",
                                "as": "skill",
                                "cond": {"$ne": ["$$skill", None]}
                            }
                        },
                        3
                    ]
                }
            }
        },
        {
            "$project": {
                "all_top_skills": 0
            }
        },
        {
            "$sort": {"signal_count": -1}
        }
    ]

    cursor = db.companies.aggregate(pipeline)
    results = []

    async for doc in cursor:
        results.append({
            "_id": str(doc["_id"]),
            "name": doc["name"],
            "industry": doc["industry"],
            "domain": doc["domain"],
            "job_count": doc["job_count"],
            "signal_count": doc["signal_count"],
            "top_skills": doc.get("top_skills", [])
        })

    return results

@app.get("/api/trends", response_model=List[TrendItem])
async def get_trends(db: AsyncIOMotorDatabase = Depends(get_database)):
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

    return trends

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Vertical Demand Graph API is running"}
