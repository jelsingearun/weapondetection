import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from backend.services.telegram_service import TelegramService

@pytest_asyncio.fixture
async def telegram_service():
    service = TelegramService()
    service.update_credentials(bot_token=# SECRET REMOVED - replace with your actual value, chat_id="test_chat")
    return service

@pytest.mark.asyncio
async def test_telegram_send_message_success(telegram_service):
    with patch("aiohttp.ClientSession.post") as mock_post:
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={"ok": True})
        mock_post.return_value.__aenter__.return_value = mock_response
        
        success = await telegram_service.send_message("Test message")
        assert success is True

@pytest.mark.asyncio
async def test_telegram_send_message_failure(telegram_service):
    with patch("aiohttp.ClientSession.post") as mock_post:
        mock_response = AsyncMock()
        mock_response.status = 400
        mock_post.return_value.__aenter__.return_value = mock_response
        
        success = await telegram_service.send_message("Test message")
        assert success is False

@pytest.mark.asyncio
async def test_telegram_test_connection(telegram_service):
    with patch("aiohttp.ClientSession.get") as mock_get:
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={"ok": True})
        mock_get.return_value.__aenter__.return_value = mock_response
        
        connected = await telegram_service.test_connection()
        assert connected is True

@pytest.mark.asyncio
async def test_update_credentials(telegram_service):
    telegram_service.update_credentials("new_token", "new_chat")
    assert telegram_service.bot_token == "new_token"
    assert telegram_service.chat_id == "new_chat"
    assert telegram_service.enabled is True
