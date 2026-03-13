import pytest
import io
import asyncio
from httpx import AsyncClient
from backend.main import app
from unittest.mock import patch, AsyncMock, MagicMock
import pytest_asyncio

@pytest_asyncio.fixture(scope="function")
async def auth_header():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/token", data={
            "username": "admin",
            "password": "test_password"
        })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

@pytest.mark.asyncio
async def test_login_success():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/token", data={
            "username": "admin",
            "password": "test_password"
        })
    assert response.status_code == 200
    assert "access_token" in response.json()

@pytest.mark.asyncio
async def test_login_failure():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/token", data={
            "username": "admin",
            "password": "wrong_password"
        })
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_list_criminals(auth_header):
    header = await auth_header if asyncio.iscoroutine(auth_header) else auth_header
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/criminals/list", headers=header)
    assert response.status_code == 200
    assert "criminals" in response.json()

@pytest.mark.asyncio
async def test_register_criminal(auth_header):
    file_content = b"fake-image-data"
    files = {"image": ("test.jpg", io.BytesIO(file_content), "image/jpeg")}
    data = {
        "criminal_id": "test_id",
        "name": "Test Subject",
        "threat_level": "High",
        "description": "Test description"
    }
    
    header = await auth_header if asyncio.iscoroutine(auth_header) else auth_header
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/criminals/register", data=data, files=files, headers=header)
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"

@pytest.mark.asyncio
async def test_detect_frame(auth_header):
    file_content = b"fake-image-data"
    files = {"file": ("test.jpg", io.BytesIO(file_content), "image/jpeg")}
    
    header = await auth_header if asyncio.iscoroutine(auth_header) else auth_header
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/detect-frame", files=files, headers=header)
    
    assert response.status_code == 200
    assert "detections" in response.json()

@pytest.mark.asyncio
async def test_telegram_status():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/telegram/status")
    assert response.status_code == 200
    assert response.json()["status"] == "success"

@pytest.mark.asyncio
async def test_telegram_config(auth_header):
    header = await auth_header if asyncio.iscoroutine(auth_header) else auth_header
    data = {"bot_token": "new_token", "chat_id": "new_chat"}
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/telegram/config", data=data, headers=header)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

@pytest.mark.asyncio
async def test_manual_alert(auth_header):
    header = await auth_header if asyncio.iscoroutine(auth_header) else auth_header
    data = {"alert_type": "WEAPON", "severity": "HIGH", "message": "Manual alert test"}
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/telegram/send-alert", data=data, headers=header)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

@pytest.mark.asyncio
async def test_websocket_video(auth_header):
    # Testing websockets with AsyncClient is tricky, but let's try a simple connection test
    # FastAPI's TestClient usually handles this better for simple tests
    pass
