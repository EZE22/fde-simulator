import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [react()],
  server: {
    // The browser sees one address, so the back end needs no cross-site rules.
    proxy: { '/health': 'http://127.0.0.1:8000' },
  },
  test: {
    environment: 'jsdom',
    setupFiles: './src/setupTests.ts',
    coverage: {
      enabled: true,
      reporter: 'text',
      include: ['src/**/*.{ts,tsx}'],
      // These only start the app and the tests, so there is nothing to test.
      exclude: ['src/main.tsx', 'src/setupTests.ts', 'src/**/*.test.tsx'],
      thresholds: { statements: 90, branches: 90, functions: 90, lines: 90 },
    },
  },
})
