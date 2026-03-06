import sys
from unittest.mock import MagicMock

# Mock motor before importing app.database
mock_motor = MagicMock()
mock_motor_asyncio = MagicMock()
mock_motor.motor_asyncio = mock_motor_asyncio
sys.modules['motor'] = mock_motor
sys.modules['motor.motor_asyncio'] = mock_motor_asyncio

from app.database import get_database, db, client, MONGODB_URL, DB_NAME

def test_get_database_returns_db_instance():
    """Test that get_database returns the configured db instance."""
    assert get_database() is db

def test_database_initialization():
    """Test that the database client is initialized with the correct URL."""
    mock_motor_asyncio.AsyncIOMotorClient.assert_called_once_with(MONGODB_URL)

def test_db_instance_creation():
    """Test that the db instance is created using the correct database name."""
    # The client is a MagicMock, so we can verify __getitem__ was called with DB_NAME
    # Or simply assert that db is client[DB_NAME]
    assert db is client[DB_NAME]
