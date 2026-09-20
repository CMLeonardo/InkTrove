import path from 'path';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  // tsconfig.json usa jsx: "preserve" (exigido pelo compilador do Next.js),
  // entao o esbuild do Vitest precisa da propria transformacao JSX explicita.
  esbuild: {
    jsx: 'automatic',
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./vitest.setup.ts'],
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
});
