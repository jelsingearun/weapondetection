import { render, screen, act } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { ToastProvider, useToast } from '../../components/ToastContainer';

const TestComponent = () => {
  const { showToast } = useToast();
  return (
    <button onClick={() => showToast({ title: 'Success', message: 'Toast Triggered', type: 'success' })}>
      Show
    </button>
  );
};

describe('ToastContainer Component', () => {
  it('shows toast when showToast is called', () => {
    render(
      <ToastProvider>
        <TestComponent />
      </ToastProvider>
    );
    
    const button = screen.getByText('Show');
    act(() => {
      button.click();
    });
    
    expect(screen.getByText(/Toast Triggered/i)).toBeInTheDocument();
  });
});
