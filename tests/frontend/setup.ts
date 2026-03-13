import '@testing-library/jest-dom';
import { vi } from 'vitest';

// Global mocks for happy-dom
if (typeof window !== 'undefined') {
  // Mock matchMedia
  Object.defineProperty(window, 'matchMedia', {
    writable: true,
    value: vi.fn().mockImplementation(query => ({
      matches: false,
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    })),
  });

  // Mock mediaDevices
  const mockMediaDevices = {
    getUserMedia: vi.fn().mockResolvedValue({
      getTracks: () => [{ stop: vi.fn() }],
    }),
  };
  
  Object.defineProperty(window.navigator, 'mediaDevices', {
    writable: true,
    configurable: true,
    value: mockMediaDevices,
  });

  // Mock permissions
  const mockPermissions = {
    query: vi.fn().mockResolvedValue({ state: 'granted' }),
  };
  
  Object.defineProperty(window.navigator, 'permissions', {
    writable: true,
    configurable: true,
    value: mockPermissions,
  });

  // Mock fetch
  window.fetch = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => ({}),
    status: 200,
    headers: { get: () => 'application/json' }
  });

  // Mock performance
  if (!window.performance) {
    (window as any).performance = { now: vi.fn().mockReturnValue(Date.now()) };
  } else {
    window.performance.now = vi.fn().mockReturnValue(Date.now());
  }
}

// Ensure global scope also has these if needed by hooks
if (typeof global !== 'undefined') {
  (global as any).fetch = window.fetch;
}
