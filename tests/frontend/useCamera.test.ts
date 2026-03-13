import { renderHook, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { useCamera } from '../../hooks/useCamera';

describe('useCamera Hook', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('starts camera successfully', async () => {
    const videoElement = document.createElement('video');
    videoElement.play = vi.fn().mockResolvedValue(undefined);
    
    // Force immediate resolution of getUserMedia
    (window.navigator.mediaDevices.getUserMedia as any).mockImplementation(async () => ({
      getTracks: () => [{ stop: vi.fn() }],
    }));

    const { result } = renderHook(() => useCamera());
    (result.current.videoRef as any).current = videoElement;

    await act(async () => {
      const startPromise = result.current.startCamera();
      
      // Wait for handler
      let attempts = 0;
      while (typeof videoElement.onloadedmetadata !== 'function' && attempts < 10) {
        await new Promise(r => setTimeout(r, 50));
        attempts++;
      }

      if (typeof videoElement.onloadedmetadata === 'function') {
        (videoElement.onloadedmetadata as Function)();
      }
      
      await startPromise;
    });

    expect(result.current.isActive).toBe(true);
  });
});
