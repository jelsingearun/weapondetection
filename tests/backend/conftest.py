import sys
from unittest.mock import MagicMock, AsyncMock, patch

# Mock heavy AI libraries before any backend imports
mock_yolo_module = MagicMock()
mock_deepface_module = MagicMock()
mock_genai_module = MagicMock()

sys.modules["ultralytics"] = mock_yolo_module
sys.modules["deepface"] = mock_deepface_module
sys.modules["google.generativeai"] = mock_genai_module

import pytest
import asyncio
from mongomock_motor import AsyncMongoMockClient

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def mock_db_instance():
    """Mock MongoDB database instance."""
    client = AsyncMongoMockClient()
    db = client["test_db"]
    return db

@pytest.fixture(autouse=True)
def mock_settings():
    """Mock settings to use test values."""
    mock_s = MagicMock()
    mock_s.MONGO_URI = "mongodb://localhost:27017"
    mock_s.DB_NAME = "test_db"
    mock_s.JWT_SECRET = # SECRET REMOVED - replace with your actual value
    mock_s.ADMIN_PASSWORD = # SECRET REMOVED - replace with your actual value
    mock_s.ACCESS_TOKEN_EXPIRE_MINUTES = 30
    mock_s.ALGORITHM = "HS256"
    mock_s.DEBUG = True
    mock_s.ALLOWED_ORIGINS = "*"
    mock_s.YOLO_MODEL_PATH = "mock_yolo.pt"
    mock_s.DEEPFACE_MODEL = "Facenet512"
    mock_s.AUTO_DOWNLOAD_MODELS = False
    mock_s.API_PREFIX = "/api/v1"
    mock_s.VERSION = "1.0.0"
    mock_s.APP_NAME = "Test Sentinel"
    
    # Critical: Patch settings in all modules where it's used at top-level
    with patch("backend.config.config.get_settings", return_value=mock_s), \
         patch("backend.main.settings", mock_s), \
         patch("backend.database.mongodb.settings", mock_s), \
         patch("backend.auth.security.settings", mock_s), \
         patch("backend.auth.deps.settings", mock_s):
        yield mock_s

@pytest.fixture(autouse=True)
def mock_db_and_services(mock_db_instance):
    """Surgical patches for db and threat engine."""
    # Mock for Database
    mock_db = MagicMock()
    mock_db.db = mock_db_instance
    mock_db.connect = AsyncMock()
    mock_db.close = AsyncMock()
    mock_db.save_alert = AsyncMock(return_value="mock_alert_id")
    mock_db.save_criminal = AsyncMock(return_value="mock_criminal_id")
    mock_db.get_all_criminals = AsyncMock(return_value=[])
    mock_db.get_recent_alerts = AsyncMock(return_value=[])
    mock_db.get_criminal_by_id = AsyncMock(return_value=None)
    mock_db.save_telegram_message = AsyncMock(return_value="mock_msg_id")

    # Mock for Threat Engine
    mock_engine = MagicMock()
    mock_engine.load_model = MagicMock()
    mock_engine.load_criminals_from_db = AsyncMock()
    mock_engine.detect = MagicMock(return_value=[])
    mock_engine.load_single_criminal = MagicMock(return_value=True)
    mock_engine.criminal_embeddings = {}
    mock_engine.yolo_model = MagicMock()
    mock_engine.deepface_available = True
    mock_engine.send_criminal_alert_telegram = AsyncMock()
    mock_engine.send_weapon_alert_telegram = AsyncMock()

    # Mock for Telegram
    mock_telegram = MagicMock()
    mock_telegram.enabled = True
    mock_telegram.bot_token = # SECRET REMOVED - replace with your actual value
    mock_telegram.chat_id = "test_chat"
    mock_telegram.test_connection = AsyncMock(return_value=True)
    mock_telegram.send_message = AsyncMock(return_value=True)

    # Patch the instances in main and in their original modules
    # This ensures both the imported app and individual service tests use the mocks
    with patch("backend.main.db", mock_db), \
         patch("backend.database.mongodb.db", mock_db), \
         patch("backend.main.dl_threat_engine", mock_engine), \
         patch("backend.services.dl_threat_engine.dl_threat_engine", mock_engine), \
         patch("backend.main.telegram_service", mock_telegram), \
         patch("backend.services.telegram_service.telegram_service", mock_telegram), \
         patch("backend.services.threat_engine.genai", mock_genai_module):
        yield {"db": mock_db, "engine": mock_engine, "telegram": mock_telegram}
