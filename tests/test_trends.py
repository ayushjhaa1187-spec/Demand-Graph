import sys
import unittest
from unittest.mock import MagicMock

# --- Mocking external dependencies ---
# NOTE: This is required because the development environment lacks
# installed dependencies (FastAPI, Motor, Pydantic).
# In a normal environment with dependencies installed, this block
# should be skipped or removed, but for this task's verification,
# we must mock everything to run the test.

try:
    import fastapi
    import motor.motor_asyncio
    import pydantic
    import bson
except ImportError:
    # Mock fastapi
    mock_fastapi = MagicMock()

    # Setup the app.get decorator to return the original function
    mock_app_instance = MagicMock()
    def side_effect_decorator(*args, **kwargs):
        def decorator(func):
            return func
        return decorator
    mock_app_instance.get.side_effect = side_effect_decorator
    mock_fastapi.FastAPI.return_value = mock_app_instance

    mock_fastapi.Depends = MagicMock()
    mock_fastapi.HTTPException = MagicMock()
    sys.modules["fastapi"] = mock_fastapi
    sys.modules["fastapi.middleware"] = MagicMock()
    sys.modules["fastapi.middleware.cors"] = MagicMock()

    # Mock motor
    mock_motor = MagicMock()
    mock_motor.motor_asyncio = MagicMock()
    mock_motor.motor_asyncio.AsyncIOMotorDatabase = MagicMock
    sys.modules["motor"] = mock_motor
    sys.modules["motor.motor_asyncio"] = mock_motor.motor_asyncio

    # Mock pydantic
    mock_pydantic = MagicMock()

    class MockBaseModel:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

        def model_dump(self):
            return self.__dict__

        def dict(self):
            return self.__dict__

    mock_pydantic.BaseModel = MockBaseModel
    mock_pydantic.Field = MagicMock(return_value=None)
    mock_pydantic.ConfigDict = MagicMock()
    sys.modules["pydantic"] = mock_pydantic

    # Mock bson
    mock_bson = MagicMock()
    mock_bson.ObjectId = MagicMock()
    sys.modules["bson"] = mock_bson

# --- Import application code ---
from app.main import get_trends

# --- Helper for async iteration ---
class AsyncIterator:
    def __init__(self, items):
        self.items = items
        self.iter = iter(items)

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            return next(self.iter)
        except StopIteration:
            raise StopAsyncIteration

class TestTrends(unittest.IsolatedAsyncioTestCase):
    async def test_get_trends_success(self):
        """Test happy path for get_trends endpoint"""

        # Setup mock db
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.jobs = mock_collection

        mock_docs = [
            {"_id": {"name": "Python", "category": "Language"}, "count": 10},
            {"_id": {"name": "React", "category": "Framework"}, "count": 5},
            {"_id": {"name": "AWS", "category": "Cloud"}, "count": 3}
        ]

        mock_cursor = AsyncIterator(mock_docs)
        mock_collection.aggregate.return_value = mock_cursor

        result = await get_trends(db=mock_db)

        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]['name'], "Python")
        self.assertEqual(result[0]['count'], 10)

        # Verify aggregation pipeline
        mock_collection.aggregate.assert_called_once()
        pipeline = mock_collection.aggregate.call_args[0][0]
        self.assertEqual(pipeline[0], {"$unwind": "$skills"})
        self.assertEqual(pipeline[1]["$group"]["_id"], {"name": "$skills.name", "category": "$skills.category"})
        self.assertEqual(pipeline[1]["$group"]["count"], {"$sum": 1})
        self.assertEqual(pipeline[2], {"$sort": {"count": -1}})
        self.assertEqual(pipeline[3], {"$limit": 10})

    async def test_get_trends_empty(self):
        """Test get_trends with no data"""

        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.jobs = mock_collection

        mock_cursor = AsyncIterator([])
        mock_collection.aggregate.return_value = mock_cursor

        result = await get_trends(db=mock_db)

        self.assertEqual(len(result), 0)
        self.assertEqual(result, [])

if __name__ == '__main__':
    unittest.main()
