import { defineConfig } from 'vitest/config';

// Unit tests for stores, hooks and components (no PWA plugin needed). E2E lives in e2e/ (Playwright).
export default defineConfig({
  esbuild: { jsx: 'automatic' },
  test: {
    environment: 'jsdom',
    include: ['src/**/*.test.{js,jsx}'],
  },
});
