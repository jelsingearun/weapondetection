import { render, screen, fireEvent, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import VideoFeed from '../../components/VideoFeed';
import * as useCameraHook from '../../hooks/useCamera';
import * as useInferenceHook from '../../hooks/useInference';
import * as useToastHook from '../../components/ToastContainer';

vi.mock('../../hooks/useCamera');
vi.mock('../../hooks/useInference');
vi.mock('../../components/ToastContainer');

describe('VideoFeed Component', () => {
  const mockCamera = { id: 'cam1', name: 'Front Desk', type: 'Surveillance' };
  const mockStartCamera = vi.fn();
  const mockStopCamera = vi.fn();
  const mockRunInference = vi.fn();
  const mockShowToast = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    
    (useCameraHook.useCamera as any).mockReturnValue({
      videoRef: { current: document.createElement('video') },
      isActive: false,
      error: null,
      startCamera: mockStartCamera,
      stopCamera: mockStopCamera
    });

    (useInferenceHook.useInference as any).mockReturnValue({
      lastMatch: null,
      runInference: mockRunInference,
      isScanningBiometrics: false,
      lastResponseMs: null,
      lastResponseStatus: null,
      lastError: null
    });

    (useToastHook.useToast as any).mockReturnValue({
      showToast: mockShowToast
    });
  });

  it('renders initialize button when camera is inactive', () => {
    render(<VideoFeed camera={mockCamera} detectionEnabled={true} />);
    expect(screen.getByText(/INITIALIZE_SURVEILLANCE/i)).toBeInTheDocument();
  });

  it('calls startCamera when initialize button is clicked', () => {
    render(<VideoFeed camera={mockCamera} detectionEnabled={true} />);
    fireEvent.click(screen.getByText(/INITIALIZE_SURVEILLANCE/i));
    expect(mockStartCamera).toHaveBeenCalled();
  });

  it('renders video/canvas when camera is active', () => {
    (useCameraHook.useCamera as any).mockReturnValue({
      videoRef: { current: document.createElement('video') },
      isActive: true,
      error: null,
      startCamera: mockStartCamera,
      stopCamera: mockStopCamera
    });

    render(<VideoFeed camera={mockCamera} detectionEnabled={true} />);
    expect(screen.queryByText(/INITIALIZE_SURVEILLANCE/i)).not.toBeInTheDocument();
    expect(screen.getByText(/AUTO_SCAN_ACTIVE/i)).toBeInTheDocument();
  });
});
