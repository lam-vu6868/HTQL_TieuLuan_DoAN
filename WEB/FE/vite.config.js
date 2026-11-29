import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import path from 'path'
import { fileURLToPath } from 'url'
import fs from "node:fs"

// Tạo lại __dirname cho môi trường ES Module
const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  //  Cấu hình chạy https với file pem (mkcert)
  server:{
    port:5173,
    https:{
      key: fs.readFileSync("./cert/localhost+2-key.pem"),
      cert: fs.readFileSync("./cert/localhost+2.pem")
    }
  }
})