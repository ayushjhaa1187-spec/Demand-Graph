import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_database

client = TestClient(app)

# Helper to mock async iterator for database cursor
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

def test_get_trends():
    # Mock data to be returned by the aggregation pipeline
    mock_trends_data = [
        {"_id": {"name": "Python", "category": "Language"}, "count": 10},
        {"_id": {"name": "FastAPI", "category": "Framework"}, "count": 8},
        {"_id": {"name": "MongoDB", "category": "Database"}, "count": 5}
    ]

    # create a mock database object
    mock_db = MagicMock()

    # Mock the aggregate method to return an async iterator
    mock_cursor = AsyncIterator(mock_trends_data)
    mock_db.jobs.aggregate.return_value = mock_cursor

    # Override the get_database dependency
    async def override_get_database():
        return mock_db

    app.dependency_overrides[get_database] = override_get_database

    # Make the request
    response = client.get("/api/trends")

    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["name"] == "Python"
    assert data[0]["category"] == "Language"
    assert data[0]["count"] == 10

    # Cleanup dependency override
    app.dependency_overrides.clear()
