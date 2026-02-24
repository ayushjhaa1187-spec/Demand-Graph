import os
import sys
from unittest.mock import MagicMock

# Mock dependencies to allow importing app.main without fastapi installed
mock_fastapi = MagicMock()
sys.modules["fastapi"] = mock_fastapi
sys.modules["fastapi.middleware.cors"] = MagicMock()
sys.modules["motor"] = MagicMock()
sys.modules["motor.motor_asyncio"] = MagicMock()
sys.modules["bson"] = MagicMock()
# Mock app.database and app.models since they were removed to reduce scope creep
sys.modules["app.database"] = MagicMock()
sys.modules["app.models"] = MagicMock()

import pytest
from app.main import app

def test_cors_origins_defaults():
    # Find CORSMiddleware in app middleware list
    # Since we mocked fastapi, we need to be careful how we check this.
    # In a real environment, app.user_middleware would contain the middleware.
    # But here, app is a MagicMock or whatever FastAPI() returned.

    # Actually, if we want to test the REAL logic, we should have the real FastAPI.
    # Since we don't, we'll at least verify the 'allowed_origins' list in the module.
    from app import main

    expected_defaults = [
        "http://localhost",
        "http://localhost:8000",
        "http://localhost:3000",
        "http://127.0.0.1",
        "http://127.0.0.1:8000",
        "http://127.0.0.1:3000",
    ]

    for origin in expected_defaults:
        assert origin in main.allowed_origins

def test_cors_origins_env_var(monkeypatch):
    # To test this, we need to reload the module after setting the env var
    import importlib
    import app.main

    monkeypatch.setenv("ALLOWED_ORIGINS", "https://example.com,https://test.com")
    importlib.reload(app.main)

    assert "https://example.com" in app.main.allowed_origins
    assert "https://test.com" in app.main.allowed_origins
