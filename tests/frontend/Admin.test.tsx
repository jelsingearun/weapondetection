import { render, screen, fireEvent, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import Admin from '../../pages/Admin/Admin';

// Mock fetch
global.fetch = vi.fn();

describe('Admin Page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders registration form', () => {
    render(<Admin />);
    expect(screen.getByText(/Vault_Access/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/e.g. ALEX_REED/i)).toBeInTheDocument();
  });

  it('handles criminal registration', async () => {
    render(<Admin />);
    
    fireEvent.change(screen.getByPlaceholderText(/e.g. ID_X_001/i), { target: { value: 'ID123' } });
    fireEvent.change(screen.getByPlaceholderText(/e.g. ALEX_REED/i), { target: { value: 'Test Subject' } });
    
    // Mock image selection
    const file = new File(['test'], 'test.png', { type: 'image/png' });
    const fileInput = screen.getByText(/UPLOAD_IMAGE_FOR_VECTORIZING/i).closest('label')?.querySelector('input')!;
    
    await act(async () => {
      fireEvent.change(fileInput, { target: { files: [file] } });
    });

    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => ({ status: 'success' }),
      status: 200,
      headers: { get: () => 'application/json' }
    });

    // Mock alert
    global.alert = vi.fn();

    await act(async () => {
      fireEvent.click(screen.getByText(/EXECUTE_DB_COMMIT/i));
    });

    expect(global.fetch).toHaveBeenCalled();
    expect(global.alert).toHaveBeenCalledWith(expect.stringContaining('SUCCESS'));
  });
});
