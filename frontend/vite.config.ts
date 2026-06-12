import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  base: '/energy/',
  server: {
    proxy: {
      '/meters': {
        target: 'http://energy_monitor:8000',
        changeOrigin: true,
      },
      '/reports': {
        target: 'http://energy_monitor:8000',
        changeOrigin: true,
      },
      '/groups': {
        target: 'http://energy_monitor:8000',
        changeOrigin: true,
      },
      '/settings': {
        target: 'http://energy_monitor:8000',
        changeOrigin: true,
      },
      '/auth': {
        target: 'http://energy_monitor:8000',
        changeOrigin: true,
      },
      '/topology': {
        target: 'http://energy_monitor:8000',
        changeOrigin: true,
      },
      '/events': {
        target: 'http://energy_monitor:8000',
        changeOrigin: true,
      }
    }
  }
})
