import { useState, useCallback, useEffect, useRef } from 'react';
import logger from '../utils/logger';

export interface DetectionResult {
  id: string;
  name: string;
  label?: string;
  type: 'CRIMINAL_FACE' | 'WEAPON' | 'VIOLENCE' | 'PERSON' | 'MOTION' | 'FACE';
  confidence: number;
  box: [number, number, number, number]; // [x, y, w, h]
  timestamp: string;
  notes?: string;
  metadata?: any;
}

export const useInference = (onAlertTriggered?: (detection: DetectionResult) => void, enabled: boolean = true) => {
  const [lastMatch, setLastMatch] = useState<DetectionResult | null>(null);
  const [allDetections, setAllDetections] = useState<DetectionResult[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isScanningBiometrics, setIsScanningBiometrics] = useState(false);
  const [wsConnected, setWsConnected] = useState(false);
  const [lastResponseMs, setLastResponseMs] = useState<number | null>(null);
  const [lastResponseStatus, setLastResponseStatus] = useState<number | null>(null);
  const [lastError, setLastError] = useState<string | null>(null);
  const isMountedRef = useRef(true);
  const processingFrameRef = useRef(false);
  const lastRequestAtRef = useRef(0);

  useEffect(() => {
    isMountedRef.current = true;
    
    return () => {
      isMountedRef.current = false;
    };
  }, []);

  useEffect(() => {
    if (!enabled) {
      setWsConnected(false);
      return;
    }
    
    // REST API is always "connected" if enabled
    setWsConnected(true);
    logger.log("✅ Connected to Real-Time Threat Engine (REST API)");
    
    return () => {
      setWsConnected(false);
    };
  }, [enabled]);

  const runInference = useCallback((videoElement: HTMLVideoElement) => {
    if (!enabled || !videoElement || !videoElement.videoWidth || !videoElement.videoHeight) {
      logger.debug(`runInference skipped: enabled=${enabled}, videoWidth=${videoElement?.videoWidth}, videoHeight=${videoElement?.videoHeight}`);
      return;
    }

    const minIntervalMs = Number(import.meta.env.VITE_INFERENCE_INTERVAL_MS || 1000);
    const now = Date.now();
    if (now - lastRequestAtRef.current < minIntervalMs) {
      return;
    }

    // Prevent concurrent frame processing
    if (processingFrameRef.current) {
      logger.debug("Frame processing already in progress, skipping");
      return;
    }

    try {
      const canvas = document.createElement('canvas');
      canvas.width = videoElement.videoWidth;
      canvas.height = videoElement.videoHeight;
      const ctx = canvas.getContext('2d');
      
      if (!ctx) {
        logger.error("Failed to get canvas context");
        return;
      }
      
      // Draw video frame to canvas
      ctx.drawImage(videoElement, 0, 0);
      logger.debug(`📹 Frame captured: ${canvas.width}x${canvas.height}`);
      
      // Convert to blob and send via REST API
      canvas.toBlob(
        async (blob) => {
          if (!blob || !isMountedRef.current) {
            logger.debug("Blob creation failed or component unmounted");
            processingFrameRef.current = false;
            return;
          }

          processingFrameRef.current = true;
          logger.debug(`📤 Sending frame blob (${blob.size} bytes) to API`);

          try {
            const requestStart = performance.now();
            const formData = new FormData();
            formData.append('file', blob, 'frame.jpg');

            const rawBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
            const normalizedBaseUrl = rawBaseUrl.endsWith('/api') ? rawBaseUrl : `${rawBaseUrl}/api`;
            const apiUrl = `${normalizedBaseUrl}/v1/detect-frame`;
            logger.debug(`API URL: ${apiUrl}`);

            const authToken = import.meta.env.VITE_AUTH_TOKEN as string | undefined;
            const headers: Record<string, string> = {};
            if (authToken) {
              headers.Authorization = `Bearer ${authToken}`;
            }

            lastRequestAtRef.current = Date.now();

            const response = await fetch(
              apiUrl,
              {
                method: 'POST',
                body: formData,
                headers,
                signal: AbortSignal.timeout(30000), // 30s timeout for detection processing
              }
            );

            logger.log(`📨 Response received: ${response.status}`);

            if (isMountedRef.current) {
              setLastResponseMs(Math.round(performance.now() - requestStart));
              setLastResponseStatus(response.status);
              setLastError(null);
            }

            if (!response.ok) {
              logger.error(`Detection API error: ${response.status} ${response.statusText}`);
              processingFrameRef.current = false;
              return;
            }

            const data = await response.json();
            logger.log(`✅ API returned ${data.detection_count} detections`);

            if (!isMountedRef.current) {
              processingFrameRef.current = false;
              return;
            }

            if (data.detections && Array.isArray(data.detections) && data.detections.length > 0) {
              logger.log(`🔍 Received ${data.detections.length} detections from API`);

              // Normalize ALL detections
              const normalized: DetectionResult[] = data.detections.map((raw: any) => {
                const det = { ...raw } as DetectionResult;
                if (!det.type && raw.label) det.type = raw.label as any;
                if (!det.box) det.box = raw.box || [0, 0, 0.5, 0.5];
                if (det.type === 'WEAPON' && !det.name) {
                  det.name = det.metadata?.weapon_type || raw.type || 'Weapon';
                }
                if (det.type === 'CRIMINAL_FACE' && !det.name) {
                  det.name = det.metadata?.name || 'Unknown Criminal';
                }
                return det;
              });

              // Store ALL detections for bounding-box rendering
              setAllDetections(normalized);

              // Pick the highest-priority detection for the alert popup
              const priority: Record<string, number> = { CRIMINAL_FACE: 3, WEAPON: 2, VIOLENCE: 1 };
              const alertDetection = normalized
                .filter((d: DetectionResult) => d.type !== 'FACE')
                .sort((a: DetectionResult, b: DetectionResult) => (priority[b.type] || 0) - (priority[a.type] || 0))[0]
                || normalized[0];

              logger.log(`✅ Primary detection: ${alertDetection.type} with name: ${alertDetection.name}`);
              setLastMatch(alertDetection);

              if (onAlertTriggered && alertDetection.type !== 'FACE') {
                try {
                  onAlertTriggered(alertDetection);
                } catch (callbackErr) {
                  logger.error("Alert callback error:", callbackErr);
                }
              }

              setIsProcessing(true);

              // Keep detections visible (5s for weapons, 3s otherwise)
              const displayDuration = alertDetection.type === 'WEAPON' ? 5000 : 3000;
              setTimeout(() => {
                if (isMountedRef.current) {
                  setLastMatch(null);
                  setAllDetections([]);
                  setIsProcessing(false);
                }
              }, displayDuration);
            } else {
              logger.debug(`No detections in response. data.detections: ${data.detections}, length: ${data.detections?.length}`);
            }
          } catch (err) {
            logger.error("Detection request error:", err);
            if (isMountedRef.current) {
              setLastError(err instanceof Error ? err.message : 'Unknown error');
            }
          } finally {
            processingFrameRef.current = false;
          }
        },
        'image/jpeg',
        0.8
      );
    } catch (err) {
      logger.error('Error capturing frame for inference:', err);
      processingFrameRef.current = false;
    }
  }, [enabled, onAlertTriggered]);

  return {
    lastMatch,
    allDetections,
    runInference,
    isProcessing,
    isScanningBiometrics,
    wsConnected,
    lastResponseMs,
    lastResponseStatus,
    lastError
  };
};
