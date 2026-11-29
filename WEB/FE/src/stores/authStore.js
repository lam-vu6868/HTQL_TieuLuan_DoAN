import { create } from "zustand";

/** @typedef {import("@/types/auth").AuthData} AuthData */
/** @typedef {import("@/types/auth").Account} Account */
/** @typedef {import("@/types/auth").AuthStatus} AuthStatus */

/**
 * Access token nằm trong RAM (không localStorage) để tránh XSS đọc được.
 * Refresh token do BE giữ trong cookie httpOnly, FE không đụng tới.
 */
export const useAuthStore = create((set) => ({
  accessToken: null,
  account: null,
  status: "idle",

  // Bắt đầu bootstrap lúc mở app (đang thử refresh bằng cookie)
  startLoading: () => set({ status: "loading" }),

  // Gọi sau login và sau refresh thành công, nhận nguyên `data` của BE
  /** @param {AuthData} data */
  setSession: (data) =>
    set({
      accessToken: data.access_token,
      account: data.account,
      status: "authenticated",
    }),

  // Gọi khi logout, refresh thất bại hoặc bị 401 không cứu được
  clearSession: () =>
    set({ accessToken: null, account: null, status: "unauthenticated" }),
}));

// Dùng ngoài React (axios interceptor): không subscribe, chỉ đọc giá trị hiện tại
export const getAccessToken = () => useAuthStore.getState().accessToken;
