import sys
import os
import unittest
import asyncio
from unittest.mock import MagicMock

# Mocking setup
sys.modules["fastapi"] = MagicMock()
sys.modules["fastapi.middleware.cors"] = MagicMock()
sys.modules["motor.motor_asyncio"] = MagicMock()
sys.modules["bson"] = MagicMock()
sys.modules["pydantic"] = MagicMock()

# Configure mocks to allow imports
sys.modules["fastapi"].FastAPI.return_value.add_middleware = MagicMock()
sys.modules["fastapi"].FastAPI.return_value.get.return_value = lambda f: f # Pass through decorator

# Mock BaseModel
class MockBaseModel:
    pass
sys.modules["pydantic"].BaseModel = MockBaseModel
sys.modules["pydantic"].Field = MagicMock()
sys.modules["pydantic"].ConfigDict = MagicMock()

# Add app to path
sys.path.append(os.getcwd())

# Now import
try:
    from app.main import list_companies
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

class AsyncIterator:
    def __init__(self, seq):
        self.iter = iter(seq)

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            return next(self.iter)
        except StopIteration:
            raise StopAsyncIteration

class TestCompanies(unittest.TestCase):
    def test_list_companies(self):
        # Mock DB
        mock_db = MagicMock()

        # Define the mocked return data from aggregate
        mock_data = [
            {
                "_id": "65d4e1f1a1b2c3d4e5f60001",
                "name": "Test Corp",
                "industry": "Tech",
                "domain": "test.com",
                "job_count": 5,
                "signal_count": 2,
                "top_skills": ["Python", "Docker", "AWS"]
            },
            {
                "_id": "65d4e1f1a1b2c3d4e5f60002",
                "name": "Empty Corp",
                "industry": "Sales",
                "domain": "empty.com",
                "job_count": 0,
                "signal_count": 0,
                "top_skills": []
            }
        ]

        # Setup aggregate to return our async iterator
        mock_db.companies.aggregate.return_value = AsyncIterator(mock_data)

        # Run the async function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        results = loop.run_until_complete(list_companies(mock_db))

        # Assertions
        self.assertEqual(len(results), 2)

        self.assertEqual(results[0]["name"], "Test Corp")
        self.assertEqual(results[0]["top_skills"], ["Python", "Docker", "AWS"])
        self.assertEqual(results[0]["_id"], "65d4e1f1a1b2c3d4e5f60001")

        self.assertEqual(results[1]["name"], "Empty Corp")
        self.assertEqual(results[1]["top_skills"], [])

        # Also verify that aggregate was called with correct pipeline (partial check)
        args, _ = mock_db.companies.aggregate.call_args
        pipeline = args[0]
        self.assertTrue(any("$unwind" in stage for stage in pipeline), "Pipeline should contain $unwind")
        self.assertTrue(any("$group" in stage for stage in pipeline), "Pipeline should contain $group")
        self.assertTrue(pipeline[-1].get("$sort") == {"signal_count": -1}, "Last stage should be sort by signal_count")

if __name__ == "__main__":
    unittest.main()
