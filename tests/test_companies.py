import pytest
from unittest.mock import MagicMock
from app.main import list_companies

class MockCursor:
    def __init__(self, items):
        self.items = items

    def __aiter__(self):
        self.iter = iter(self.items)
        return self

    async def __anext__(self):
        try:
            return next(self.iter)
        except StopIteration:
            raise StopAsyncIteration

@pytest.mark.asyncio
async def test_list_companies_pagination():
    # Mock the database
    mock_db = MagicMock()
    mock_cursor = MockCursor([])
    mock_db.companies.aggregate.return_value = mock_cursor

    # Call with custom args
    await list_companies(skip=20, limit=50, db=mock_db)

    # Check assertions
    mock_db.companies.aggregate.assert_called_once()
    args, _ = mock_db.companies.aggregate.call_args
    pipeline = args[0]

    skip_stage = next((s for s in pipeline if "$skip" in s), None)
    limit_stage = next((s for s in pipeline if "$limit" in s), None)

    assert skip_stage is not None
    assert limit_stage is not None
    assert skip_stage["$skip"] == 20
    assert limit_stage["$limit"] == 50
