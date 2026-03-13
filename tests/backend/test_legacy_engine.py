import pytest
import numpy as np
from backend.services.threat_engine import ThreatEngine
from unittest.mock import MagicMock, patch

@pytest.fixture
def legacy_engine():
    return ThreatEngine()

def test_legacy_engine_detect_face(legacy_engine):
    with patch("backend.services.threat_engine.cv2.CascadeClassifier.detectMultiScale") as mock_detect:
        mock_detect.return_value = [[10, 10, 50, 50]]
        frame = np.zeros((400, 400, 3), dtype=np.uint8)
        detections = legacy_engine.detect(frame)
        assert any(d["type"] == "FACE" for d in detections)

def test_legacy_engine_detect_darkness(legacy_engine):
    # Black frame should trigger high darkness
    # Ensure frame is black
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    detections = legacy_engine.detect(frame)
    
    # In threat_engine.py:
    # if avg_brightness < 40:
    #    detections.append({"type": "HIGH DARKNESS", ...})
    
    found = False
    for d in detections:
        if "DARKNESS" in str(d.get("type", "")).upper():
            found = True
            break
    assert found, f"DARKNESS not found in {detections}"
