import { AUTH_ENDPOINTS } from "@/constants/api";
import { useAuthStore } from "@/stores/authStore";
import { authApi } from "./axiosClient";

const store = () => useAuthStore.getState();

export async function login(credentials) {
  const { data } = await authApi.post(AUTH_ENDPOINTS.LOGIN, credentials);
  store().setSession(data.data);
  return data.data.account;
}

// Xin access token mới bằng cookie. Bootstrap dùng ở đây, interceptor (bước 5) cũng sẽ dùng lại
export async function refreshSession() {
  const { data } = await authApi.post(AUTH_ENDPOINTS.REFRESH);
  store().setSession(data.data);
  return data.data.access_token;
}

export async function logout() {
  try {
    await authApi.post(AUTH_ENDPOINTS.LOGOUT); // BE chỉ cần cookie
  } finally {
    store().clearSession(); // lỗi mạng cũng vẫn xoá phiên phía FE
  }
}

// Chạy 1 lần khi mở app: thử khôi phục phiên bằng cookie refresh token
// Nếu không có sẽ bị dính lỗi liên quan đến việc có sẵn Strict mode
let bootstrapPromise = null;
export function bootstrapAuth() {
  if (!bootstrapPromise) {
    store().startLoading();
    bootstrapPromise = refreshSession().catch(() => store().clearSession());
  }
  return bootstrapPromise;
}