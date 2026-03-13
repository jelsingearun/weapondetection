import { render, screen, fireEvent, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import Alerts from '../../pages/Alerts/Alerts';

// Mock AlertCard
vi.mock('../../components/AlertCard', () => ({
  default: ({ alert }: any) => <div data-testid="alert-card">{alert.type}</div>
}));

// Mock fetch
global.fetch = vi.fn();

describe('Alerts Page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => ({ message: 'Online' }),
      status: 200,
    });
  });

  it('renders title and form', () => {
    render(<Alerts />);
    expect(screen.getByText(/THREAT_CENTRAL/i)).toBeInTheDocument();
    expect(screen.getByText(/Secure Dispatch Config/i)).toBeInTheDocument();
  });

  it('renders alert cards from state', () => {
    render(<Alerts />);
    expect(screen.getAllByTestId('alert-card').length).toBeGreaterThan(0);
  });

  it('handles telegram config saving', async () => {
    render(<Alerts />);
    const tokenInput = screen.getByPlaceholderText(/BOT_TOKEN_HASH/i);
    const chatIdInput = screen.getByPlaceholderText(/-100.../i);
    const saveButton = screen.getByText(/COMMIT SECURE DISPATCH/i);

    fireEvent.change(tokenInput, { target: { value: 'test-token' } });
    fireEvent.change(chatIdInput, { target: { value: '123' } });

    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ status: 'success' }),
      status: 200,
    });

    await act(async () => {
      fireEvent.click(saveButton);
    });

    expect(global.fetch).toHaveBeenCalled();
  });
});
