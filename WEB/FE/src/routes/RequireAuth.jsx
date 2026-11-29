import { Navigate, Outlet } from "react-router";
import { ROUTES } from "@/constants/routes";
import { useAuthStore } from "@/stores/authStore";

// Chặn người chưa đăng nhập. Con của nó chỉ render khi đã có phiên.
export default function RequireAuth() {
  const status = useAuthStore((s) => s.status);

  // Bootstrap chưa xong thì chưa được kết luận "chưa đăng nhập"
  if (status === "idle" || status === "loading") {
    return <div className="p-8 text-center text-gray-500">Đang tải...</div>;
  }

  if (status !== "authenticated") {
    return <Navigate to={ROUTES.LOGIN} replace />;
  }

  return <Outlet />;
}