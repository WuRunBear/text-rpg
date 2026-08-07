import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const port = Number(env.VITE_PORT || 5173)

  return {
    plugins: [vue()],
    server: {
      host: true,
      allowedHosts: true,
      port,
      proxy: {
        // 代理到 Python 后端 (FastAPI/Flask)
        '/api': {
          target: 'http://localhost:8000',
          changeOrigin: true,
        },
      },
    },
  }
})
