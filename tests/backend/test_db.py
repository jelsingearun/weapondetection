import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from backend.database.mongodb import Database
from mongomock_motor import AsyncMongoMockClient

@pytest_asyncio.fixture
async def mock_db():
    db_service = Database()
    db_service.client = AsyncMongoMockClient()
    db_service.db = db_service.client["test_db"]
    return db_service

@pytest.mark.asyncio
async def test_db_save_alert(mock_db):
    alert_data = {"label": "weapon", "confidence": 0.9}
    alert_id = await mock_db.save_alert(alert_data)
    assert alert_id is not None
    
    recent = await mock_db.get_recent_alerts(limit=1)
    assert len(recent) == 1
    assert recent[0]["label"] == "weapon"

@pytest.mark.asyncio
async def test_db_save_criminal(mock_db):
    criminal_data = {"criminal_id": "C1", "name": "John Doe"}
    doc_id = await mock_db.save_criminal(criminal_data)
    assert doc_id is not None
    
    criminal = await mock_db.get_criminal_by_id("C1")
    assert criminal["name"] == "John Doe"

@pytest.mark.asyncio
async def test_db_telegram_messages(mock_db):
    msg = {"message_id": "M1", "text": "Hello"}
    await mock_db.save_telegram_message(msg)
    
    # Verify save works (no specific getter implemented in mongodb.py that returns all messages)
    # but we can check the collection directly
    count = await mock_db.db.telegram_messages.count_documents({})
    assert count == 1
