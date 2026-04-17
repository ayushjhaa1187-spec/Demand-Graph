import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from app.main import app
from app.database import get_database

class MockCursor:
    def __init__(self, data):
        self.data = data
        self.index = 0

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self.index < len(self.data):
            result = self.data[self.index]
            self.index += 1
            return result
        raise StopAsyncIteration

# Dependency override fixture
@pytest.fixture
def override_get_database():
    mock_db = MagicMock()
    app.dependency_overrides[get_database] = lambda: mock_db
    yield mock_db
    app.dependency_overrides = {}

@pytest.fixture
def client():
    return TestClient(app)

def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Vertical Demand Graph API is running"}

def test_list_companies(client, override_get_database):
    mock_db = override_get_database

    # Mock data returned by the database aggregation
    mock_data = [
        {
            "_id": "60d5ecb54f1c9c001f8e4e1a",
            "name": "Tech Innovators",
            "industry": "Technology",
            "domain": "techinnovators.com",
            "job_count": 2,
            "signal_count": 5,
            "all_skills": [
                {"name": "Python", "category": "Language"},
                {"name": "Python", "category": "Language"},
                {"name": "React", "category": "Framework"}
            ]
        },
        {
            "_id": "60d5ecb54f1c9c001f8e4e1b",
            "name": "Finance Pros",
            "industry": "Finance",
            "domain": "financepros.com",
            "job_count": 1,
            "signal_count": 10,
            "all_skills": [
                {"name": "Java", "category": "Language"},
                {"name": "SQL", "category": "Database"}
            ]
        },
        {
            "_id": "60d5ecb54f1c9c001f8e4e1c",
            "name": "Empty Company",
            "industry": "Retail",
            "domain": "retail.com",
            "job_count": 0,
            "signal_count": 0,
            "all_skills": []
        }
    ]

    mock_db.companies.aggregate.return_value = MockCursor(mock_data)

    response = client.get("/api/companies")

    assert response.status_code == 200
    data = response.json()

    # Verify the aggregate pipeline was called correctly
    mock_db.companies.aggregate.assert_called_once()
    pipeline_arg = mock_db.companies.aggregate.call_args[0][0]
    assert isinstance(pipeline_arg, list)
    assert len(pipeline_arg) > 0

    # Check that sorting by signal count (descending) is applied
    assert len(data) == 3
    assert data[0]["name"] == "Finance Pros"
    assert data[0]["signal_count"] == 10

    assert data[1]["name"] == "Tech Innovators"
    assert data[1]["signal_count"] == 5

    assert data[2]["name"] == "Empty Company"
    assert data[2]["signal_count"] == 0

    # Check that top skills are correctly calculated
    tech_innovators = next(c for c in data if c["name"] == "Tech Innovators")
    assert "Python" in tech_innovators["top_skills"]
    assert tech_innovators["top_skills"][0] == "Python"  # Most frequent
    assert "React" in tech_innovators["top_skills"]

    finance_pros = next(c for c in data if c["name"] == "Finance Pros")
    assert "Java" in finance_pros["top_skills"]

    empty_company = next(c for c in data if c["name"] == "Empty Company")
    assert empty_company["top_skills"] == []

def test_list_companies_empty(client, override_get_database):
    mock_db = override_get_database

    mock_db.companies.aggregate.return_value = MockCursor([])

    response = client.get("/api/companies")

    assert response.status_code == 200
    assert response.json() == []

def test_list_companies_missing_skills(client, override_get_database):
    mock_db = override_get_database

    mock_data = [
        {
            "_id": "60d5ecb54f1c9c001f8e4e1a",
            "name": "No Skills Company",
            "industry": "Technology",
            "domain": "noskills.com",
            "job_count": 1,
            "signal_count": 1,
            # Missing all_skills entirely to test .get() behavior
        }
    ]

    mock_db.companies.aggregate.return_value = MockCursor(mock_data)

    response = client.get("/api/companies")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["top_skills"] == []

def test_list_companies_database_error(client, override_get_database):
    mock_db = override_get_database

    # Mock an error when aggregating
    mock_db.companies.aggregate.side_effect = Exception("Database connection failed")

    with pytest.raises(Exception, match="Database connection failed"):
        response = client.get("/api/companies")
