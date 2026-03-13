import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from backend.services.dl_threat_engine import DeepLearningThreatEngine
from backend.config.config import get_settings
import numpy as np
import base64
import cv2

@pytest_asyncio.fixture
async def threat_engine():
    with patch("backend.services.dl_threat_engine.DeepLearningThreatEngine.load_model"):
        engine = DeepLearningThreatEngine()
        engine.settings = get_settings()
        engine.deepface_available = True
        return engine

@pytest.mark.asyncio
async def test_dl_engine_load_criminals(threat_engine):
    mock_db = AsyncMock()
    mock_db.get_all_criminals = AsyncMock(return_value=[
        {
            "criminal_id": "1",
            "name": "Test",
            "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==",
            "status": "ACTIVE"
        }
    ])
    
    with patch("backend.services.dl_threat_engine.DeepFace.represent") as mock_repr, \
         patch("backend.services.dl_threat_engine.cv2.imdecode") as mock_imdecode:
        
        mock_imdecode.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_repr.return_value = [{"embedding": [0.1] * 512}]
        
        await threat_engine.load_criminals_from_db(mock_db)
    
    assert "1" in threat_engine.criminal_embeddings
    assert threat_engine.criminals_data["1"]["name"] == "Test"

@pytest.mark.asyncio
async def test_dl_engine_detect_weapons(threat_engine):
    mock_model = MagicMock()
    mock_result = MagicMock()
    
    # Mocking appropriate structure for result.boxes
    mock_box = MagicMock()
    mock_box.xyxy = np.array([[0, 0, 100, 100]])
    mock_box.conf = np.array([0.9])
    mock_box.cls = np.array([0])
    
    mock_result.boxes = [mock_box]
    mock_result.names = {0: "revolver"}
    mock_model.predict.return_value = [mock_result]
    
    threat_engine.yolo_model = mock_model
    
    # Ensure YOLO is enabled in mocks
    threat_engine.settings.ENABLE_HEURISTIC_WEAPON_DETECTION = False
    
    # Mock face detection to avoid errors
    with patch("backend.services.dl_threat_engine.DeepFace.extract_faces") as mock_extract, \
         patch("backend.services.dl_threat_engine.DeepFace.represent") as mock_repr:
        mock_extract.return_value = []
        mock_repr.return_value = []
        
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        detections = threat_engine.detect(frame)
    
    assert len(detections) > 0
    assert any("revolver" in str(d).lower() for d in detections)
