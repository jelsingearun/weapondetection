import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import Dashboard from '../../pages/Dashboard/Dashboard';

// Mock VideoFeed
vi.mock('../../components/VideoFeed', () => ({
  default: () => <div data-testid="video-feed">Video Feed Mock</div>
}));

describe('Dashboard Page', () => {
  it('renders title and subtext', () => {
    render(<Dashboard />);
    expect(screen.getByText(/Auto_Monitor/i)).toBeInTheDocument();
  });

  it('renders video feed component', () => {
    render(<Dashboard />);
    expect(screen.getByTestId('video-feed')).toBeInTheDocument();
  });

  it('renders system logs', () => {
    render(<Dashboard />);
    expect(screen.getByText(/System_Log/i)).toBeInTheDocument();
  });
});
