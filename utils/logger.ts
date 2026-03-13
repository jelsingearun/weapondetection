/**
 * Production-Safe Logging Utility
 * Prevents console leakage in production builds
 */

const isDevelopment = import.meta.env.MODE === 'development';
const levelOrder = ['debug', 'info', 'warn', 'error'] as const;
const configuredLevel = (import.meta.env.VITE_LOG_LEVEL || 'debug').toLowerCase();
const minLevelIndex = Math.max(0, levelOrder.indexOf(configuredLevel as typeof levelOrder[number]));

const shouldLog = (level: typeof levelOrder[number]) => {
  if (!isDevelopment) {
    return false;
  }
  return levelOrder.indexOf(level) >= minLevelIndex;
};

interface Logger {
  log: (...args: any[]) => void;
  warn: (...args: any[]) => void;
  error: (...args: any[]) => void;
  debug: (...args: any[]) => void;
}

export const logger: Logger = {
  log: (...args: any[]) => {
    if (shouldLog('info')) {
      console.log(...args);
    }
  },
  
  warn: (...args: any[]) => {
    if (shouldLog('warn')) {
      console.warn(...args);
    }
  },
  
  error: (...args: any[]) => {
    if (isDevelopment) {
      console.error(...args);
    } else {
      // In production, send to error tracking service
      // Example: Sentry.captureException(args[0]);
    }
  },
  
  debug: (...args: any[]) => {
    if (shouldLog('debug')) {
      console.debug(...args);
    }
  }
};

export default logger;
