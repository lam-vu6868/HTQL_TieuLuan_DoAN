import { Link } from "react-router";
import { ROLE_HOME } from "@/constants/roles";
import { ROUTES } from "@/constants/routes";
import { useAuthStore } from "@/stores/authStore";

export default function ForbiddenPage() {
  const account = useAuthStore((s) => s.account);
  const backTo = account ? ROLE_HOME[account.role] : ROUTES.LOGIN;

  return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-4">
      <h1 className="text-4xl font-bold">403</h1>
      <p className="text-gray-600">Bạn không có quyền truy cập trang này.</p>
      <Link to={backTo} className="rounded border px-3 py-1">
        {account ? "Về trang chủ của bạn" : "Về trang đăng nhập"}
      </Link>
    </div>
  );
}