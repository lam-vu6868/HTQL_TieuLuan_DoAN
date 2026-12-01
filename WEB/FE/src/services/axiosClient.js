import axios from "axios";
import { API_BASE_URL } from "@/constants/api";
import { getAccessToken } from "@/stores/authStore";

const baseConfig = {
  baseURL: API_BASE_URL,
  withCredentials: true, // bắt buộc để trình duyệt gửi/nhận cookie refresh token
  timeout: 15000,
  // KHÔNG set Content-Type mặc định: axios tự gắn application/json khi data là object,
  // và để trình duyệt tự gắn multipart boundary khi data là FormData (upload file).
};

// Instance "sạch": không interceptor, dùng cho login / refresh / logout
export const authApi = axios.create(baseConfig);

// Instance nghiệp vụ: tự gắn access token vào header
export const api = axios.create(baseConfig);

api.interceptors.request.use((config) => {
  const token = getAccessToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
