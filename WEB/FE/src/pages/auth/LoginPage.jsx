import { useState } from "react";
import { Navigate } from "react-router";
import { motion } from "framer-motion";
import { Mail, Lock } from "lucide-react";
import { ROLE_HOME } from "@/constants/roles";
import { login } from "@/services/authService";
import { useAuthStore } from "@/stores/authStore";
import { getErrorMessage } from "@/utils/error";
import Input from "@/components/ui/Input";
import Button from "@/components/ui/Button";

export default function LoginPage() {
  const status = useAuthStore((s) => s.status);
  const account = useAuthStore((s) => s.account);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (status === "idle" || status === "loading") {
    return <div className="flex min-h-screen items-center justify-center text-muted">Đang tải...</div>;
  }
  if (status === "authenticated" && account) {
    return <Navigate to={ROLE_HOME[account.role]} replace />;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login({ email, password });
    } catch (err) {
      setError(getErrorMessage(err, "Đăng nhập thất bại"));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-screen bg-bg">
      <motion.div
        initial={{ opacity: 0, x: -16 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.4, ease: "easeOut" }}
        className="hidden flex-1 flex-col items-center justify-center bg-primary p-12 text-white lg:flex"
      >
        <div className="mb-6 flex h-16 w-16 items-center justify-center rounded-2xl bg-white/15 text-3xl font-bold">
          H
        </div>
        <h1 className="text-4xl font-bold">HTTT07</h1>
        <p className="mt-3 text-lg text-white/90">Hệ thống quản lý Tiểu luận &amp; Đồ án</p>
        <p className="mt-1 text-sm text-white/70">Đại học Bình Dương</p>
      </motion.div>

      <div className="flex flex-1 items-center justify-center p-6">
        <motion.form
          onSubmit={handleSubmit}
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.35, delay: 0.1, ease: "easeOut" }}
          className="w-full max-w-sm space-y-4 rounded-xl border border-border bg-surface p-8 shadow-sm"
        >
          <div className="mb-2 text-center lg:hidden">
            <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-primary text-xl font-bold text-white">
              H
            </div>
          </div>

          <div>
            <h2 className="text-2xl font-semibold">Đăng nhập</h2>
            <p className="mt-1 text-sm text-muted">Vui lòng nhập thông tin tài khoản</p>
          </div>

          <Input
            label="Email"
            inputType="email"
            Icon={Mail}
            placeHolder="you@example.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            showRequiredMark={false}
          />

          <Input
            label="Mật khẩu"
            isPassword
            Icon={Lock}
            placeHolder="••••••••"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            showRequiredMark={false}
            error={error || undefined}
          />

          <Button type="submit" className="w-full" loading={submitting}>
            Đăng nhập
          </Button>

          <p className="text-center text-xs text-muted">Liên hệ quản trị viên nếu quên mật khẩu</p>
        </motion.form>
      </div>
    </div>
  );
}
