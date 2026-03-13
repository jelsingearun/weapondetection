import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { describe, it, expect } from 'vitest';
import Navbar from '../../components/Navbar';

describe('Navbar Component', () => {
  it('renders brand name', () => {
    render(
      <BrowserRouter>
        <Navbar />
      </BrowserRouter>
    );
    expect(screen.getByText(/SENTINEL/i)).toBeInTheDocument();
  });

  it('renders navigation links', () => {
    render(
      <BrowserRouter>
        <Navbar />
      </BrowserRouter>
    );
    expect(screen.getByText(/Monitor/i)).toBeInTheDocument();
    expect(screen.getByText(/Threats/i)).toBeInTheDocument();
    expect(screen.getByText(/Biometrics/i)).toBeInTheDocument();
  });
});
