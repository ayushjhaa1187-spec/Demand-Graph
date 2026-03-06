import sys
from unittest.mock import MagicMock

# Mock dependencies to allow importing app.main
mock_fastapi = MagicMock()
mock_fastapi.FastAPI = MagicMock()
mock_fastapi.Depends = MagicMock()
mock_fastapi.HTTPException = MagicMock()

# Passthrough for decorators
def mock_decorator(*args, **kwargs):
    def wrapper(func):
        return func
    return wrapper

mock_fastapi.FastAPI.return_value.get = mock_decorator
mock_fastapi.FastAPI.return_value.on_event = mock_decorator

mock_cors = MagicMock()
mock_motor = MagicMock()
mock_bson = MagicMock()
mock_pydantic = MagicMock()
mock_pydantic.BaseModel = MagicMock
mock_pydantic.Field = MagicMock
mock_pydantic.ConfigDict = MagicMock

sys.modules["fastapi"] = mock_fastapi
sys.modules["fastapi.middleware.cors"] = mock_cors
sys.modules["motor"] = mock_motor
sys.modules["motor.motor_asyncio"] = mock_motor
sys.modules["bson"] = mock_bson
sys.modules["pydantic"] = mock_pydantic

# Now we can import TestClient and the app
from fastapi.testclient import TestClient
from app.main import app

def test_health_check():
    """Test that the health_check endpoint returns the expected response using TestClient."""
    client = TestClient(app)
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Vertical Demand Graph API is running"}
    print("test_health_check passed!")

if __name__ == "__main__":
    try:
        test_health_check()
        print("All tests passed.")
    except AssertionError as e:
        print(f"Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"An error occurred during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
