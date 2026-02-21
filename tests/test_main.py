import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from app.main import app, get_database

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

client = TestClient(app)

def test_list_companies():
    # Mock data that simulates the aggregation pipeline output
    mock_data = [
        {
            "_id": "company1",
            "name": "Company A",
            "industry": "Tech",
            "domain": "Software",
            "job_count": 5,
            "signal_count": 2,
            "all_skills": [{"name": "Python"}, {"name": "Python"}, {"name": "FastAPI"}]
        },
        {
            "_id": "company2",
            "name": "Company B",
            "industry": "Finance",
            "domain": "Banking",
            "job_count": 10,
            "signal_count": 20, # Higher signal count, should be first
            "all_skills": [{"name": "Java"}, {"name": "Spring"}, {"name": "Java"}, {"name": "SQL"}]
        }
    ]

    # Create mock database
    mock_db = MagicMock()
    # Mock the collection 'companies' and its 'aggregate' method
    mock_db.companies.aggregate.return_value = MockAsyncCursor(mock_data)

    # Override the dependency
    app.dependency_overrides[get_database] = lambda: mock_db

    # Make request
    response = client.get("/api/companies")

    # Verify status code
    assert response.status_code == 200

    data = response.json()

    # Verify sorting (by signal_count desc)
    assert len(data) == 2
    assert data[0]["name"] == "Company B"
    assert data[1]["name"] == "Company A"

    # Verify Company B data
    company_b = data[0]
    assert company_b["_id"] == "company2"
    assert company_b["signal_count"] == 20
    assert "Java" in company_b["top_skills"]
    assert "Spring" in company_b["top_skills"]
    assert len(company_b["top_skills"]) <= 3

    # Verify Company A data
    company_a = data[1]
    assert company_a["_id"] == "company1"
    assert company_a["top_skills"][0] == "Python" # Most frequent

    # Clean up
    app.dependency_overrides = {}
