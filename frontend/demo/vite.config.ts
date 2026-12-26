import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Builds the interface with made-up data instead of the backend, for a preview on Vercel.
// The normal build (vite.config.ts) does not include anything from this directory.
export default defineConfig({
  plugins: [
    react(),
    {
      name: 'demo-entry',
      transformIndexHtml: {
        order: 'pre',
        handler: (html) => html.replace('/src/main.tsx', '/demo/main.ts'),
      },
    },
  ],
  base: '/',
  build: { outDir: 'dist-demo' },
})
