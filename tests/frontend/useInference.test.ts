import { renderHook, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { useInference } from '../../hooks/useInference';

describe('useInference Hook', () => {
  const mockOnAlert = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    vi.stubEnv('VITE_INFERENCE_INTERVAL_MS', '0');
    
    (window.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => ({ detections: [], detection_count: 0 }),
      status: 200,
      headers: { get: () => 'application/json' }
    });
  });

  it('runs inference and handles response', async () => {
    const mockData = { 
      detections: [{ 
        type: 'WEAPON', 
        label: 'gun', 
        confidence: 0.9, 
        box: [0,0,1,1],
        metadata: { weapon_type: 'handgun' }
      }], 
      detection_count: 1 
    };

    (window.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockData,
      status: 200,
      headers: { get: () => 'application/json' }
    });

    const { result } = renderHook(() => useInference(mockOnAlert, true));
    
    const mockVideo = document.createElement('video');
    Object.defineProperty(mockVideo, 'videoWidth', { value: 640 });
    Object.defineProperty(mockVideo, 'videoHeight', { value: 480 });

    // Mock canvas.toBlob
    const mockCanvas = document.createElement('canvas');
    vi.spyOn(document, 'createElement').mockImplementation((tagName) => {
      if (tagName === 'canvas') return mockCanvas;
      return document.createElement(tagName);
    });
    
    mockCanvas.toBlob = vi.fn((callback) => {
      // Simulate real async toBlob
      setTimeout(() => {
        callback(new Blob([], { type: 'image/jpeg' }));
      }, 0);
    });

    await act(async () => {
      result.current.runInference(mockVideo);
    });

    // Wait for the async chain: runInference -> toBlob -> fetch -> json -> setLastMatch
    await vi.waitFor(() => {
      if (!result.current.lastMatch) {
         throw new Error('Detection not processed');
      }
    }, { timeout: 3000 });

    expect(window.fetch).toHaveBeenCalled();
    expect(result.current.lastMatch?.type).toBe('WEAPON');
  });
});
