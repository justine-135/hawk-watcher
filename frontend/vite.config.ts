import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/state': 'http://localhost:8000',
      '/next': 'http://localhost:8000',
      '/restart': 'http://localhost:8000',
      '/stream': 'http://localhost:8000',
    },
  },
  build: {
    outDir: 'dist',
  },
})
