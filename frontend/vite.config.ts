import path from 'node:path';
import tailwindcss from '@tailwindcss/vite';
import { tanstackRouter } from '@tanstack/router-plugin/vite';
import react from '@vitejs/plugin-react';
import type { Plugin } from 'vite';
import { defineConfig } from 'vitest/config';

import { buildLlmsTxt, buildPricingMd } from './src/modules/public/content/aiFiles';

/**
 * Serves `/llms.txt` and `/pricing.md` in development and writes them into the
 * build, generated from the website's own page list and pricing data.
 */
function aiAssistantFiles(): Plugin {
  const files: Record<string, { build: () => string; type: string }> = {
    'llms.txt': { build: buildLlmsTxt, type: 'text/plain; charset=utf-8' },
    'pricing.md': { build: buildPricingMd, type: 'text/markdown; charset=utf-8' },
  };
  return {
    name: 'lakio-ai-assistant-files',
    configureServer(server) {
      server.middlewares.use((request, response, next) => {
        const file = files[(request.url ?? '').replace(/^\//, '').split('?')[0] ?? ''];
        if (!file) return next();
        response.setHeader('Content-Type', file.type);
        response.end(file.build());
      });
    },
    generateBundle() {
      for (const [fileName, file] of Object.entries(files)) {
        this.emitFile({ type: 'asset', fileName, source: file.build() });
      }
    },
  };
}

export default defineConfig({
  plugins: [
    tanstackRouter({
      target: 'react',
      autoCodeSplitting: true,
      routesDirectory: './src',
      virtualRouteConfig: './src/app/routes.ts',
      generatedRouteTree: './src/app/routeTree.gen.ts',
    }),
    react(),
    tailwindcss(),
    aiAssistantFiles(),
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  server: {
    port: 3000,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: false,
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: false,
    setupFiles: ['./src/test/setup.ts'],
  },
});
