import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(import.meta.dirname, './src'),
    },
  },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
  },
  server: {
    port: 3000,
    proxy: {
      // Dev server proxies the API and health routes to the Python app.
      '/api': 'http://localhost:8000',
      '/_health': 'http://localhost:8000',
      '/_ready': 'http://localhost:8000',
    },
  },
})
