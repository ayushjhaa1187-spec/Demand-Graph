import sys
from unittest.mock import MagicMock

# --- MOCK SETUP ---
mock_fastapi = MagicMock()

# Configure app.get to be a pass-through decorator
def mock_get(*args, **kwargs):
    def decorator(func):
        return func
    return decorator

mock_app_instance = MagicMock()
mock_app_instance.get.side_effect = mock_get
mock_fastapi.FastAPI.return_value = mock_app_instance

sys.modules["fastapi"] = mock_fastapi
sys.modules["fastapi.middleware.cors"] = MagicMock()

mock_pydantic = MagicMock()
class MockBaseModel:
    def __init__(self, **kwargs):
        pass
mock_pydantic.BaseModel = MockBaseModel
mock_pydantic.Field = MagicMock(return_value=None)
mock_pydantic.ConfigDict = MagicMock()
sys.modules["pydantic"] = mock_pydantic

sys.modules["motor"] = MagicMock()
sys.modules["motor.motor_asyncio"] = MagicMock()

mock_bson = MagicMock()
mock_bson.ObjectId = str
sys.modules["bson"] = mock_bson
# ------------------

import unittest
from app.main import list_companies

class AsyncIterator:
    def __init__(self, items):
        self.items = items

    def __aiter__(self):
        self._iter = iter(self.items)
        return self

    async def __anext__(self):
        try:
            return next(self._iter)
        except StopIteration:
            raise StopAsyncIteration

class TestListCompanies(unittest.IsolatedAsyncioTestCase):
    async def test_list_companies(self):
        mock_db = MagicMock()

        expected_docs = [
            {
                "_id": "comp1",
                "name": "Test Corp",
                "industry": "Tech",
                "domain": "test.com",
                "job_count": 10,
                "signal_count": 5,
                "top_skills": ["Python", "Rust", "Go"]
            },
            {
                "_id": "comp2",
                "name": "Old Corp",
                "industry": "Finance",
                "domain": "old.com",
                "job_count": 2,
                "signal_count": 1,
                "top_skills": ["Excel"]
            }
        ]

        mock_cursor = AsyncIterator(expected_docs)
        mock_db.companies.aggregate.return_value = mock_cursor

        results = await list_companies(mock_db)

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["name"], "Test Corp")
        self.assertEqual(results[0]["top_skills"], ["Python", "Rust", "Go"])
        self.assertEqual(results[0]["signal_count"], 5)
        self.assertEqual(results[1]["signal_count"], 1)

if __name__ == '__main__':
    unittest.main()
