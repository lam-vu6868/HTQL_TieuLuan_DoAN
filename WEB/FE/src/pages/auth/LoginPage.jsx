// WEB\FE\src\pages\LoginPage.jsx
import { useState } from "react";
import { Navigate } from "react-router";
import { ROLE_HOME } from "@/constants/roles";
import { login } from "@/services/authService";
import { useAuthStore } from "@/stores/authStore";
import { getErrorMessage } from "@/utils/error";

export default function LoginPage() {
  const status = useAuthStore((s) => s.status);
  const account = useAuthStore((s) => s.account);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  // Đang bootstrap thì chưa vội hiện form, tránh nháy
  if (status === "idle" || status === "loading") {
    return <div className="p-8 text-center text-gray-500">Đang tải...</div>;
  }

  // Đã đăng nhập (kể cả khôi phục từ cookie) thì về trang chủ theo role
  if (status === "authenticated" && account) {
    return <Navigate to={ROLE_HOME[account.role]} replace />;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login({ email, password }); // thành công thì store đổi, component tự Navigate
    } catch (err) {
      setError(getErrorMessage(err, "Đăng nhập thất bại"));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm space-y-4 rounded-lg bg-white p-6 shadow"
      >
        <h1 className="text-xl font-semibold">Đăng nhập</h1>

        <input
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Email"
          className="w-full rounded border px-3 py-2"
        />
        <input
          type="password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Mật khẩu"
          className="w-full rounded border px-3 py-2"
        />

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          type="submit"
          disabled={submitting}
          className="w-full rounded bg-blue-600 py-2 text-white disabled:opacity-50"
        >
          {submitting ? "Đang đăng nhập..." : "Đăng nhập"}
        </button>
      </form>
    </div>
  );
}