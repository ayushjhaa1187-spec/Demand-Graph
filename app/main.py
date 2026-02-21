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
        # Optimization: Remove large arrays before unwinding to save memory
        {
            "$project": {
                "jobs": 0,
                "signals": 0
            }
        },
        # Optimization: Calculate top skills in DB
        {
            "$unwind": {
                "path": "$all_skills",
                "preserveNullAndEmptyArrays": True
            }
        },
        {
            "$group": {
                "_id": {
                    "company_id": "$_id",
                    "skill_name": "$all_skills.name"
                },
                "count": { "$sum": 1 },
                # Keep company metadata from the first document encountered
                "doc": { "$first": "$$ROOT" }
            }
        },
        {
            "$sort": { "count": -1 }
        },
        {
            "$group": {
                "_id": "$_id.company_id",
                "top_skills": {
                    "$push": "$_id.skill_name"
                },
                # Restore the document structure
                "doc": { "$first": "$doc" }
            }
        },
        {
            "$project": {
                "_id": "$doc._id",
                "name": "$doc.name",
                "industry": "$doc.industry",
                "domain": "$doc.domain",
                "job_count": "$doc.job_count",
                "signal_count": "$doc.signal_count",
                "top_skills": {
                    "$slice": [
                        {
                            "$filter": {
                                "input": "$top_skills",
                                "as": "s",
                                "cond": { "$ne": ["$$s", None] }
                            }
                        },
                        3
                    ]
                }
            }
        },
        {
            "$sort": { "signal_count": -1 }
        }
    ]

    # Executing the basic pipeline first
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
