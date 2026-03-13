import cv2
import numpy as np
import logging
from datetime import datetime
from typing import List, Optional, Dict
import google.generativeai as genai
from backend.config.config import get_settings
import base64
import asyncio

logger = logging.getLogger("sentinel.services.threat_engine")

class Detection:
    def __init__(self, id: str, label: str, confidence: float, box: List[float], metadata: Optional[Dict] = None):
        self.id = id
        self.label = label
        self.confidence = confidence
        self.box = box  # [x, y, w, h] normalized
        self.timestamp = datetime.utcnow().isoformat()
        self.metadata = metadata or {}
    
    def to_dict(self):
        return {
            "id": self.id,
            "label": self.label,
            "confidence": self.confidence,
            "box": self.box,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }

class ThreatEngine:
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path
        self.model = None
        self.fgbg = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=16, detectShadows=True)
        self.min_area = 500
        
        # Load Haar Cascade for face detection
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        # Cache for criminal faces
        self.criminal_faces = {}
        self.criminals_data = {}
        
        # Debounce mechanism for alerts to prevent spam
        self.last_criminal_alert_time = {}  # Dict to store last alert time per criminal_id
        self.last_weapon_alert_time = 0  # Last time a weapon alert was sent
        self.alert_cooldown = 30  # Seconds between same alerts
        
        # Weapon tracking to avoid duplicate detections
        self.tracked_weapons = {}  # Dict to store tracked weapon positions
        self.weapon_alert_cooldown = 20  # Seconds between weapon alerts
        
        # Initialize Gemini API
        settings = get_settings()
        if settings.GEMINI_API_KEY:
            try:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                self.gemini_available = True
                logger.info("✅ Gemini AI initialized for enhanced threat analysis")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini: {e}")
                self.gemini_available = False
        else:
            self.gemini_available = False
            logger.warning("⚠️  Gemini API key not provided. Using heuristic mode only.")
        
        logger.info(f"ThreatEngine initialized with face detection enabled")

    def load_model(self):
        """Load face detection model and criminal database."""
        if self.model_path and "yolo" in self.model_path.lower():
            logger.info("Loading YOLO model (Simulated)...")
            self.model = "MOCK_YOLO_MODEL"
        else:
            logger.info("Using OpenCV Haar Cascade for face detection")
        
        logger.info("Face detection engine ready")
    
    async def load_criminals_from_db(self, db):
        """Load criminal faces from database for matching."""
        try:
            criminals = await db.get_all_criminals()
            logger.info(f"Loading {len(criminals)} criminal profiles for face matching...")
            
            for criminal in criminals:
                criminal_id = criminal.get('criminal_id')
                image_base64 = criminal.get('image_base64')
                
                if criminal_id and image_base64:
                    try:
                        # Decode base64 image
                        img_data = base64.b64decode(image_base64)
                        nparr = np.frombuffer(img_data, np.uint8)
                        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                        
                        if img is not None:
                            # Store the face image for matching
                            self.criminal_faces[criminal_id] = img
                            self.criminals_data[criminal_id] = {
                                'name': criminal.get('name', 'Unknown'),
                                'threat_level': criminal.get('threat_level', 'MEDIUM'),
                                'description': criminal.get('description', ''),
                                'criminal_id': criminal_id
                            }
                            logger.info(f"✅ Loaded face for: {criminal.get('name')}")
                        else:
                            logger.warning(f"Failed to decode image for {criminal_id}")
                    except Exception as e:
                        logger.error(f"Error loading criminal {criminal_id}: {e}")
            
            logger.info(f"✅ Loaded {len(self.criminal_faces)} criminal faces for recognition")
        except Exception as e:
            logger.error(f"Failed to load criminals from database: {e}")
    
    async def send_criminal_alert_telegram(self, criminal_name: str, criminal_id: str, confidence: float, threat_level: str):
        """Send Telegram alert when criminal is identified with cooldown to prevent spam."""
        try:
            from services.telegram_service import telegram_service
            from database.mongodb import db
            from datetime import datetime
            import time
            
            # Check cooldown - don't send alerts for same criminal too frequently
            current_time = time.time()
            last_alert = self.last_criminal_alert_time.get(criminal_id, 0)
            time_since_last = current_time - last_alert
            
            if time_since_last < self.alert_cooldown:
                logger.debug(f"⏱️  Cooldown active for {criminal_name}. Last alert was {time_since_last:.0f}s ago. Skipping alert.")
                return
            
            if telegram_service.enabled:
                # Determine severity based on threat level
                severity_map = {
                    "CRITICAL": "CRITICAL",
                    "Violent Crimes": "HIGH",
                    "HIGH": "HIGH",
                    "MEDIUM": "MEDIUM",
                    "LOW": "LOW"
                }
                
                severity = severity_map.get(threat_level, "HIGH")
                
                success = await telegram_service.send_detection_alert(
                    detection_type="Criminal Face Match",
                    severity=severity,
                    confidence=confidence,
                    location="Real-time Feed",
                    criminal_id=criminal_id,
                    criminal_name=criminal_name
                )
                
                if success:
                    # Update last alert time
                    self.last_criminal_alert_time[criminal_id] = current_time
                    logger.info(f"✅ Telegram alert sent for criminal: {criminal_name}")
                    
                    # Save alert to database
                    try:
                        telegram_record = {
                            "message_id": f"msg_{datetime.utcnow().timestamp()}",
                            "chat_id": telegram_service.chat_id,
                            "text": f"Criminal detected: {criminal_name} (Confidence: {confidence:.1%})",
                            "message_type": "criminal_detection",
                            "detection_type": "Criminal Face Match",
                            "severity": severity,
                            "criminal_id": criminal_id,
                            "criminal_name": criminal_name,
                            "confidence": float(confidence),
                            "status": "sent",
                            "timestamp": datetime.utcnow().isoformat()
                        }
                        await db.save_telegram_message(telegram_record)
                        logger.debug(f"Alert saved to database")
                    except Exception as db_err:
                        logger.error(f"Failed to save alert to database: {db_err}")
                else:
                    logger.warning(f"Failed to send telegram alert for {criminal_name}")
            else:
                logger.debug("Telegram not configured - skipping alert")
        except Exception as e:
            logger.error(f"Failed to send telegram alert: {e}")
    
    def load_single_criminal(self, criminal_data: dict):
        """Load a single criminal face into memory (sync version for immediate use)."""
        try:
            criminal_id = criminal_data.get('criminal_id')
            image_base64 = criminal_data.get('image_base64')
            
            if criminal_id and image_base64:
                # Decode base64 image
                img_data = base64.b64decode(image_base64)
                nparr = np.frombuffer(img_data, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if img is not None:
                    # Store the face image for matching
                    self.criminal_faces[criminal_id] = img
                    self.criminals_data[criminal_id] = {
                        'name': criminal_data.get('name', 'Unknown'),
                        'threat_level': criminal_data.get('threat_level', 'MEDIUM'),
                        'description': criminal_data.get('description', ''),
                        'criminal_id': criminal_id
                    }
                    logger.info(f"✅ Dynamically loaded face for: {criminal_data.get('name')} (ID: {criminal_id})")
                    return True
                else:
                    logger.warning(f"Failed to decode image for {criminal_id}")
                    return False
            return False
        except Exception as e:
            logger.error(f"Error loading single criminal face: {e}")
            return False


    
    def match_face(self, face_roi):
        """Match detected face against criminal database using template matching."""
        if not self.criminal_faces:
            logger.debug("No criminal faces loaded; skipping match")
            return None, 0.0
        
        best_match = None
        best_score = 0.0
        
        try:
            # Resize face for comparison
            face_resized = cv2.resize(face_roi, (100, 100))
            face_gray = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY) if len(face_resized.shape) == 3 else face_resized
            
            for criminal_id, criminal_img in self.criminal_faces.items():
                # Resize criminal image
                criminal_resized = cv2.resize(criminal_img, (100, 100))
                criminal_gray = cv2.cvtColor(criminal_resized, cv2.COLOR_BGR2GRAY) if len(criminal_resized.shape) == 3 else criminal_resized
                
                # Calculate similarity using histogram comparison
                hist1 = cv2.calcHist([face_gray], [0], None, [256], [0, 256])
                hist2 = cv2.calcHist([criminal_gray], [0], None, [256], [0, 256])
                
                # Normalize histograms
                cv2.normalize(hist1, hist1, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
                cv2.normalize(hist2, hist2, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
                
                # Compare histograms
                score = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
                
                if score > best_score:
                    best_score = score
                    best_match = criminal_id
            
            # Threshold for positive match
            if best_score > 0.65:  # Slightly lower threshold to allow matches
                return best_match, best_score
                
        except Exception as e:
            logger.error(f"Face matching error: {e}")
        
        return None, 0.0

    def detect(self, frame_np: np.ndarray) -> List[Detection]:
        """
        Run face detection and criminal matching on video frame.
        """
        detections = []
        
        if frame_np is None:
            logger.error("Frame is None")
            return detections
        
        if not isinstance(frame_np, np.ndarray):
            logger.error(f"Frame is not numpy array, got {type(frame_np)}")
            return detections
            
        if frame_np.size == 0:
            logger.error("Frame is empty")
            return detections
            
        try:
            height, width = frame_np.shape[:2]
        except Exception as e:
            logger.error(f"Failed to get frame dimensions: {e}")
            return detections
        
        # Convert to grayscale for face detection
        try:
            gray = cv2.cvtColor(frame_np, cv2.COLOR_BGR2GRAY)
        except Exception as e:
            logger.error(f"Failed to convert frame to grayscale: {e}")
            return detections
        
        # Detect faces
        try:
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=4,
                minSize=(30, 30)
            )
        except Exception as e:
            logger.error(f"Face cascade detection failed: {e}")
            return detections
        
        logger.info(f"Detected {len(faces)} face(s) in frame")
        if len(faces) == 0:
            logger.warning("No faces detected in frame (Haar Cascade)")
        

        
        # Process face detection
        for (x, y, w, h) in faces:
            # Extract face ROI
            face_roi = frame_np[y:y+h, x:x+w]
            
            # Normalize coordinates
            box = [x / width, y / height, w / width, h / height]
            
            # Always emit a generic face detection for UI visibility
            detections.append({
                "id": f"face_{int(datetime.now().timestamp()*1000)}",
                "label": "FACE",
                "type": "FACE",
                "confidence": 1.0,
                "box": box,
                "metadata": {
                    "detection_method": "Haar Cascade",
                    "severity": "INFO"
                },
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Try to match against criminal database
            matched_id, confidence = self.match_face(face_roi)
            if not matched_id:
                logger.debug("Face detected but no criminal match (or below threshold)")
                continue
            
            if matched_id in self.criminals_data:
                # CRIMINAL MATCH FOUND!
                criminal_info = self.criminals_data[matched_id]
                
                detection = Detection(
                    id=f"criminal_match_{int(datetime.now().timestamp()*1000)}",
                    label="CRIMINAL_FACE",
                    confidence=float(confidence),
                    box=box,
                    metadata={
                        "name": criminal_info['name'],
                        "criminal_id": criminal_info['criminal_id'],
                        "threat_level": criminal_info['threat_level'],
                        "notes": criminal_info['description'],
                        "match_confidence": float(confidence),
                        "detection_method": "Face Recognition"
                    }
                )
                
                # Override to_dict to include criminal info
                det_dict = detection.to_dict()
                det_dict['name'] = criminal_info['name']
                det_dict['type'] = 'CRIMINAL_FACE'
                det_dict['notes'] = criminal_info['description']
                
                detections.append(det_dict)
                logger.warning(f"🚨 CRIMINAL DETECTED: {criminal_info['name']} (Confidence: {confidence:.2%})")
                
                # Send Telegram alert when criminal is identified
                try:
                    asyncio.create_task(
                        self.send_criminal_alert_telegram(
                            criminal_name=criminal_info['name'],
                            criminal_id=matched_id,
                            confidence=confidence,
                            threat_level=criminal_info['threat_level']
                        )
                    )
                except Exception as e:
                    logger.error(f"Failed to queue telegram alert: {e}")
        
        return detections
    


threat_engine = ThreatEngine()
