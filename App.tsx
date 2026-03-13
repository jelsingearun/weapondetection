
import React, { Suspense } from 'react';
import { HashRouter, Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import ErrorBoundary from './components/ErrorBoundary';
import { ToastProvider } from './components/ToastContainer';

const Dashboard = React.lazy(() => import('./pages/Dashboard/Dashboard'));
const Alerts = React.lazy(() => import('./pages/Alerts/Alerts'));
const Admin = React.lazy(() => import('./pages/Admin/Admin'));

const PageFallback: React.FC = () => (
  <div className="w-full py-16 text-center text-slate-400 text-sm font-mono">
    Loading...
  </div>
);

const App: React.FC = () => {
  return (
    <ErrorBoundary>
      <ToastProvider>
        <HashRouter>
          <div className="min-h-screen flex flex-col">
            <Navbar />
            <main className="flex-1 container mx-auto p-4 md:p-6">
              <Suspense fallback={<PageFallback />}>
                <Routes>
                  <Route path="/" element={<Navigate to="/dashboard" replace />} />
                  <Route path="/dashboard" element={<Dashboard />} />
                  <Route path="/alerts" element={<Alerts />} />
                  <Route path="/admin" element={<Admin />} />
                </Routes>
              </Suspense>
            </main>
          </div>
        </HashRouter>
      </ToastProvider>
    </ErrorBoundary>
  );
};

export default App;
