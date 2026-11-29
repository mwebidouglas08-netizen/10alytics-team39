import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({
  plugins: [react()],
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules')) {
            if (/node_modules\/(recharts|recharts-scale|victory-vendor|react-smooth|d3-)/.test(id)) return 'charts'
            return 'vendor'
          }
        },
      },
    },
  },
})
