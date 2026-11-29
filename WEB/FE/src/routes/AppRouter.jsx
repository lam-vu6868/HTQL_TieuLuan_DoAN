import { BrowserRouter, Routes, Route, Navigate } from "react-router";
import { ROLES, ROLE_HOME } from "@/constants/roles";
import { ROUTES } from "@/constants/routes";
import { useAuthStore } from "@/stores/authStore";
import LoginPage from "@/pages/auth/LoginPage";
import ForbiddenPage from "@/pages/ForbiddenPage";
import ManagerHomePage from "@/pages/manager/ManagerHomePage";
import LecturerHomePage from "@/pages/lecturer/LecturerHomePage";
import StudentHomePage from "@/pages/student/StudentHomePage";
import RequireAuth from "./RequireAuth";
import RequireRole from "./RequireRole";

// "/" chỉ là cửa chuyển hướng: đưa mỗi role về trang chủ của mình
function HomeRedirect() {
  const account = useAuthStore((s) => s.account);
  return <Navigate to={ROLE_HOME[account.role] ?? ROUTES.FORBIDDEN} replace />;
}

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Công khai */}
        <Route path={ROUTES.LOGIN} element={<LoginPage />} />
        <Route path={ROUTES.FORBIDDEN} element={<ForbiddenPage />} />

        {/* Phải đăng nhập */}
        <Route element={<RequireAuth />}>
          <Route path={ROUTES.ROOT} element={<HomeRedirect />} />

          <Route element={<RequireRole allowedRoles={[ROLES.MANAGER]} />}>
            <Route path={ROLE_HOME[ROLES.MANAGER]} element={<ManagerHomePage />} />
          </Route>

          <Route element={<RequireRole allowedRoles={[ROLES.LECTURER]} />}>
            <Route path={ROLE_HOME[ROLES.LECTURER]} element={<LecturerHomePage />} />
          </Route>

          <Route element={<RequireRole allowedRoles={[ROLES.STUDENT]} />}>
            <Route path={ROLE_HOME[ROLES.STUDENT]} element={<StudentHomePage />} />
          </Route>
        </Route>

        {/* Đường dẫn lạ → về gốc, để guard quyết định đi đâu */}
        <Route path="*" element={<Navigate to={ROUTES.ROOT} replace />} />
      </Routes>
    </BrowserRouter>
  );
}