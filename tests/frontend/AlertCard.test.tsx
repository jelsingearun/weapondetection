import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import AlertCard from '../../components/AlertCard';

describe('AlertCard Component', () => {
  const mockAlert = {
    id: '1',
    type: 'WEAPON',
    camera: 'CAM-01',
    confidence: 0.95,
    timestamp: new Date().toISOString(),
    dataset: 'TEST',
    status: 'CRITICAL'
  };

  it('renders weapon alert with critical styling', () => {
    render(<AlertCard alert={mockAlert} />);
    expect(screen.getByText(/WEAPON DETECTED/i)).toBeInTheDocument();
    expect(screen.getByText(/95.0%/)).toBeInTheDocument();
  });

  it('renders generic alert', () => {
    const genericAlert = { ...mockAlert, type: 'INTRUSION', status: 'WARNING' };
    render(<AlertCard alert={genericAlert} />);
    expect(screen.getByText(/INTRUSION DETECTED/i)).toBeInTheDocument();
  });

  it('displays the correct time', () => {
    render(<AlertCard alert={mockAlert} />);
    const timeString = new Date(mockAlert.timestamp).toLocaleTimeString();
    expect(screen.getByText(timeString)).toBeInTheDocument();
  });
});
