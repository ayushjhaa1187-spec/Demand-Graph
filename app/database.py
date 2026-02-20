import os
from motor.motor_asyncio import AsyncIOMotorClient

# Provide a default for local testing or CI (though it won't connect without a real server)
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "demand_graph")

client = AsyncIOMotorClient(MONGODB_URL)
db = client[DB_NAME]

def get_database():
    return db
