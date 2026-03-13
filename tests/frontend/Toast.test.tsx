import { render, screen, fireEvent, act } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import Toast from '../../components/Toast';

describe('Toast Component', () => {
  it('renders message and type', () => {
    render(
      <Toast 
        id="1" 
        title="Success" 
        message="Test Message" 
        type="success" 
        onClose={() => {}} 
      />
    );
    expect(screen.getByText(/Success/i)).toBeInTheDocument();
    expect(screen.getByText(/Test Message/i)).toBeInTheDocument();
  });

  it('calls onClose when close button is clicked', () => {
    const mockClose = vi.fn();
    render(
      <Toast 
        id="1" 
        title="Info" 
        message="Test Message" 
        type="info" 
        onClose={mockClose} 
      />
    );
    const closeButton = screen.getByRole('button');
    fireEvent.click(closeButton);
    expect(mockClose).toHaveBeenCalledWith("1");
  });

  it('calls onClose after duration', () => {
    vi.useFakeTimers();
    const mockClose = vi.fn();
    render(
      <Toast 
        id="1" 
        title="Warning" 
        message="Test Message" 
        type="warning" 
        onClose={mockClose} 
        duration={1000} 
      />
    );
    
    act(() => {
      vi.advanceTimersByTime(1001);
    });
    
    expect(mockClose).toHaveBeenCalledWith("1");
    vi.useRealTimers();
  });
});
