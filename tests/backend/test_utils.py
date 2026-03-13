import pytest
import numpy as np
import cv2
from unittest.mock import patch, MagicMock
from backend.utils.face_helpers import extract_face_haar

def test_extract_face_haar():
    # Create a dummy frame
    frame = np.zeros((200, 200, 3), dtype=np.uint8)
    # We can't easily test Haar without a real face, but we can mock the classifier
    with patch("backend.utils.face_helpers.cv2.CascadeClassifier.detectMultiScale") as mock_detect:
        mock_detect.return_value = [[10, 10, 50, 50]]
        # Mock CascadeClassifier to avoid file not found
        with patch("backend.utils.face_helpers.cv2.CascadeClassifier") as mock_class:
            mock_class.return_value.detectMultiScale = mock_detect
            faces = extract_face_haar(frame)
            assert len(faces) == 1
            assert faces[0].shape == (50, 50, 3)
