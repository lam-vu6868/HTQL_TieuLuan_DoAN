// Địa chỉ BE, đặt trong FE/.env: 
export const API_BASE_URL = import.meta.env.VITE_API_URL ?? "https://localhost:8000";

// Đường dẫn endpoint auth (khớp router prefix="/auth" ở BE)
export const AUTH_ENDPOINTS = Object.freeze({
  LOGIN: "/auth/login",
  REFRESH: "/auth/refresh",
  LOGOUT: "/auth/logout",
  ME: "/auth/me",
});