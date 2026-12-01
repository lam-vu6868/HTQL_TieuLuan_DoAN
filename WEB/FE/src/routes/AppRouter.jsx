import { BrowserRouter, Routes, Route, Navigate } from "react-router";
import { ROLES, ROLE_HOME } from "@/constants/roles";
import { ROUTES } from "@/constants/routes";
import { useAuthStore } from "@/stores/authStore";
import LoginPage from "@/pages/auth/LoginPage";
import ForbiddenPage from "@/pages/ForbiddenPage";
import PlaceholderPage from "@/components/PlaceholderPage";
import AppShell from "@/components/layout/AppShell";
import ManagerHomePage from "@/pages/manager/ManagerHomePage";
import LecturerHomePage from "@/pages/lecturer/LecturerHomePage";
import StudentHomePage from "@/pages/student/StudentHomePage";
import RequireAuth from "./RequireAuth";
import RequireRole from "./RequireRole";

function HomeRedirect() {
  const account = useAuthStore((s) => s.account);
  return <Navigate to={ROLE_HOME[account.role] ?? ROUTES.FORBIDDEN} replace />;
}

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path={ROUTES.LOGIN} element={<LoginPage />} />
        <Route path={ROUTES.FORBIDDEN} element={<ForbiddenPage />} />

        <Route element={<RequireAuth />}>
          <Route path={ROUTES.ROOT} element={<HomeRedirect />} />

          <Route element={<RequireRole allowedRoles={[ROLES.MANAGER]} />}>
            <Route element={<AppShell />}>
              <Route path={ROUTES.MANAGER.HOME} element={<ManagerHomePage />} />
              <Route path={ROUTES.MANAGER.STATISTICS} element={<PlaceholderPage title="Thống kê" />} />
            </Route>
          </Route>

          <Route element={<RequireRole allowedRoles={[ROLES.LECTURER]} />}>
            <Route element={<AppShell />}>
              <Route path={ROUTES.LECTURER.HOME} element={<LecturerHomePage />} />
              <Route path={ROUTES.LECTURER.REGISTRATIONS} element={<PlaceholderPage title="Duyệt đề tài" />} />
              <Route path={ROUTES.LECTURER.SUBMISSIONS} element={<PlaceholderPage title="Bài nộp & chấm điểm" />} />
              <Route path={ROUTES.LECTURER.MILESTONES} element={<PlaceholderPage title="Mốc thời gian" />} />
            </Route>
          </Route>

          <Route element={<RequireRole allowedRoles={[ROLES.STUDENT]} />}>
            <Route element={<AppShell />}>
              <Route path={ROUTES.STUDENT.HOME} element={<StudentHomePage />} />
              <Route path={ROUTES.STUDENT.REGISTRATIONS} element={<PlaceholderPage title="Đăng ký đề tài" />} />
              <Route path={ROUTES.STUDENT.GROUP} element={<PlaceholderPage title="Nhóm của tôi" />} />
              <Route path={ROUTES.STUDENT.SUBMISSIONS} element={<PlaceholderPage title="Nộp bài" />} />
              <Route path={ROUTES.STUDENT.RESULT} element={<PlaceholderPage title="Kết quả" />} />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<Navigate to={ROUTES.ROOT} replace />} />
      </Routes>
    </BrowserRouter>
  );
}
