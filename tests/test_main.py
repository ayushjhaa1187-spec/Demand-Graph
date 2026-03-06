import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, AsyncMock

from app.main import app
from app.database import get_database

client = TestClient(app)

class MockAsyncCursor:
    def __init__(self, items):
        self.items = items
        self.index = 0

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self.index < len(self.items):
            item = self.items[self.index]
            self.index += 1
            return item
        else:
            raise StopAsyncIteration

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Vertical Demand Graph API is running"}

def test_list_companies_success():
    mock_companies_data = [
        {
            "_id": "507f1f77bcf86cd799439011",
            "name": "Nebula AI",
            "industry": "Artificial Intelligence",
            "domain": "nebula.ai",
            "job_count": 2,
            "signal_count": 1,
            "all_skills": [
                {"name": "Python", "category": "Language"},
                {"name": "Python", "category": "Language"},
                {"name": "React", "category": "Framework"}
            ]
        },
        {
            "_id": "507f1f77bcf86cd799439012",
            "name": "CyberGuard",
            "industry": "Security",
            "domain": "cyberguard.net",
            "job_count": 1,
            "signal_count": 0,
            "all_skills": [
                {"name": "AWS", "category": "Cloud"}
            ]
        }
    ]

    expected_response = [
        {
            "_id": "507f1f77bcf86cd799439011",
            "name": "Nebula AI",
            "industry": "Artificial Intelligence",
            "domain": "nebula.ai",
            "job_count": 2,
            "signal_count": 1,
            "top_skills": ["Python", "React"]
        },
        {
            "_id": "507f1f77bcf86cd799439012",
            "name": "CyberGuard",
            "industry": "Security",
            "domain": "cyberguard.net",
            "job_count": 1,
            "signal_count": 0,
            "top_skills": ["AWS"]
        }
    ]

    mock_db = MagicMock()
    mock_cursor = MockAsyncCursor(mock_companies_data)
    mock_db.companies.aggregate.return_value = mock_cursor

    app.dependency_overrides[get_database] = lambda: mock_db

    try:
        response = client.get("/api/companies")
        assert response.status_code == 200
        assert response.json() == expected_response
        mock_db.companies.aggregate.assert_called_once()
    finally:
        app.dependency_overrides.clear()

def test_list_companies_empty():
    mock_companies_data = []
    expected_response = []

    mock_db = MagicMock()
    mock_cursor = MockAsyncCursor(mock_companies_data)
    mock_db.companies.aggregate.return_value = mock_cursor

    app.dependency_overrides[get_database] = lambda: mock_db

    try:
        response = client.get("/api/companies")
        assert response.status_code == 200
        assert response.json() == expected_response
        mock_db.companies.aggregate.assert_called_once()
    finally:
        app.dependency_overrides.clear()
