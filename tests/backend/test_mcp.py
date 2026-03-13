import pytest
from backend.mcp_client.mcp_client import mcp_client
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_mcp_client_send_context():
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        success = await mcp_client.send_context({"test": "data"})
        assert success is True

@pytest.mark.asyncio
async def test_mcp_client_close():
    with patch("httpx.AsyncClient.aclose") as mock_close:
        await mcp_client.close()
        assert mock_close.called
