import { Navigate, Outlet } from "react-router";
import { ROUTES } from "@/constants/routes";
import { useAuthStore } from "@/stores/authStore";

// Đặt BÊN TRONG RequireAuth. allowedRoles: mảng các ROLES được vào.
export default function RequireRole({ allowedRoles }) {
  const account = useAuthStore((s) => s.account);

  if (!account) {
    return <Navigate to={ROUTES.LOGIN} replace />;
  }

  if (!allowedRoles.includes(account.role)) {
    return <Navigate to={ROUTES.FORBIDDEN} replace />;
  }

  return <Outlet />;
}