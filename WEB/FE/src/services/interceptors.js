import { useAuthStore } from "@/stores/authStore";
import { api } from "./axiosClient";
import { refreshSession } from "./authService";

// Dedup refresh: nhiều request 401 cùng lúc chỉ gọi 1 lần POST /auth/refresh
let refreshPromise = null;
function refreshOnce() {
  if (refreshPromise) return refreshPromise;

  refreshPromise = refreshSession().finally(() => {
    refreshPromise = null; // reset để lần hết hạn sau còn refresh được
  });
  return refreshPromise;
}

// Vite HMR reload module → tránh gắn interceptor chồng chất
let installed = false;

export function setupInterceptors() {
  if (installed) return;
  installed = true;

  api.interceptors.response.use(
    (response) => response,

    async (error) => {
      const originalRequest = error.config;

      // Chỉ xử lý 401, và mỗi request chỉ retry 1 lần (tránh vòng lặp vô hạn)
      if (
        error.response?.status !== 401 ||
        !originalRequest ||
        originalRequest._retry
      ) {
        return Promise.reject(error);
      }
      originalRequest._retry = true;

      try {
        // refreshSession() đã gọi setSession() → store có token mới
        await refreshOnce();
      } catch {
        // Refresh cũng fail → hết phiên → xoá state, đẩy ra /login
        useAuthStore.getState().clearSession();
        return Promise.reject(error);
      }

      // Retry: request interceptor ở axiosClient tự gắn token mới từ store
      return api(originalRequest);
    }
  );
}