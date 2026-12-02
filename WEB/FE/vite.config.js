import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import path from 'path'
import { fileURLToPath } from 'url'
import fs from "node:fs"

// Tạo lại __dirname cho môi trường ES Module
const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)

const keyPath = path.resolve(__dirname, "./cert/localhost+2-key.pem")
const certPath = path.resolve(__dirname, "./cert/localhost+2.pem")
const hasLocalCert = fs.existsSync(keyPath) && fs.existsSync(certPath)

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  // Chỉ bật HTTPS local khi có sẵn cert mkcert (tránh lỗi khi build trong Docker)
  server: {
    port: 5173,
    ...(hasLocalCert
      ? {
          https: {
            key: fs.readFileSync(keyPath),
            cert: fs.readFileSync(certPath),
          },
        }
      : {}),
  },
})