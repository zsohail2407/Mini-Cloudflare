import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// In development, Vite forwards every /api request to the FastAPI backend.
// On the VMs, Nginx does the same job, so the frontend code never changes.
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
