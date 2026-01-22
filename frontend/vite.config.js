import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    host: '0.0.0.0',
    port: 3456,
    proxy: {
      '/api': {
        target: 'http://backend:8765',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://backend:8765',
        ws: true,
      },
    },
  },
})
