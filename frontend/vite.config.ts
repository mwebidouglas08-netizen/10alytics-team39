import { defineConfig } from 'vite'
import { loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), 'VITE_')
  const apiProxy = {
    '/api': {
      target: (env.VITE_API_PROXY_TARGET || 'http://127.0.0.1:8000').replace(/\/+$/, ''),
      changeOrigin: true,
    },
  }
  return {
    plugins: [react()],
    server: {
      host: '0.0.0.0',
      proxy: apiProxy,
    },
    preview: { proxy: apiProxy },
    build: {
      rollupOptions: {
        output: {
          manualChunks(id) {
            if (id.includes('node_modules')) {
              if (/node_modules\/(recharts|recharts-scale|victory-vendor|react-smooth|d3-)/.test(id)) return 'charts'
              return 'vendor'
            }
          }
        },
      },
    },
  }
})
