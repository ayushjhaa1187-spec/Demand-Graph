import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app
from app.database import get_database

# Mock Async Cursor for Mongo aggregation
class MockAsyncCursor:
    def __init__(self, items):
        self.items = items
        self.iterator = iter(items)

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            return next(self.iterator)
        except StopIteration:
            raise StopAsyncIteration

def test_get_trends_success():
    # Mock data to be returned by the aggregation pipeline
    mock_trends_data = [
        {"_id": {"name": "Python", "category": "Language"}, "count": 10},
        {"_id": {"name": "React", "category": "Framework"}, "count": 8},
        {"_id": {"name": "AWS", "category": "Cloud"}, "count": 5}
    ]

    # Expected response from the API
    expected_response = [
        {"name": "Python", "category": "Language", "count": 10},
        {"name": "React", "category": "Framework", "count": 8},
        {"name": "AWS", "category": "Cloud", "count": 5}
    ]

    # Create a mock database
    mock_db = MagicMock()

    # Configure the mock aggregation pipeline result
    # db.jobs.aggregate(pipeline) returns a cursor
    mock_cursor = MockAsyncCursor(mock_trends_data)
    mock_db.jobs.aggregate.return_value = mock_cursor

    # Override the dependency
    app.dependency_overrides[get_database] = lambda: mock_db

    client = TestClient(app)

    try:
        response = client.get("/api/trends")

        assert response.status_code == 200
        assert response.json() == expected_response

        # Verify that aggregate was called
        mock_db.jobs.aggregate.assert_called_once()

    finally:
        # Clean up dependency overrides
        app.dependency_overrides.clear()

def test_get_trends_empty():
    # Mock empty data
    mock_trends_data = []

    # Expected response
    expected_response = []

    # Create a mock database
    mock_db = MagicMock()

    # Configure the mock aggregation pipeline result
    mock_cursor = MockAsyncCursor(mock_trends_data)
    mock_db.jobs.aggregate.return_value = mock_cursor

    # Override the dependency
    app.dependency_overrides[get_database] = lambda: mock_db

    client = TestClient(app)

    try:
        response = client.get("/api/trends")

        assert response.status_code == 200
        assert response.json() == expected_response

        # Verify that aggregate was called
        mock_db.jobs.aggregate.assert_called_once()

    finally:
        # Clean up dependency overrides
        app.dependency_overrides.clear()
