import { BrowserRouter, Routes, Route, Navigate } from "react-router";
import { ROLES, ROLE_HOME } from "@/constants/roles";
import { ROUTES } from "@/constants/routes";
import { useAuthStore } from "@/stores/authStore";
import LoginPage from "@/pages/auth/LoginPage";
import ForbiddenPage from "@/pages/ForbiddenPage";
import AppShell from "@/components/layout/AppShell";
import ManagerHomePage from "@/pages/manager/ManagerHomePage";
import ManagerStatisticsPage from "@/pages/manager/ManagerStatisticsPage";
import LecturerHomePage from "@/pages/lecturer/LecturerHomePage";
import LecturerRegistrationsPage from "@/pages/lecturer/LecturerRegistrationsPage";
import LecturerSubmissionsPage from "@/pages/lecturer/LecturerSubmissionsPage";
import LecturerMilestonesPage from "@/pages/lecturer/LecturerMilestonesPage";
import StudentHomePage from "@/pages/student/StudentHomePage";
import StudentRegistrationsPage from "@/pages/student/StudentRegistrationsPage";
import StudentGroupPage from "@/pages/student/StudentGroupPage";
import StudentSubmissionsPage from "@/pages/student/StudentSubmissionsPage";
import StudentResultPage from "@/pages/student/StudentResultPage";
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
              <Route path={ROUTES.MANAGER.STATISTICS} element={<ManagerStatisticsPage />} />
            </Route>
          </Route>

          <Route element={<RequireRole allowedRoles={[ROLES.LECTURER]} />}>
            <Route element={<AppShell />}>
              <Route path={ROUTES.LECTURER.HOME} element={<LecturerHomePage />} />
              <Route path={ROUTES.LECTURER.REGISTRATIONS} element={<LecturerRegistrationsPage />} />
              <Route path={ROUTES.LECTURER.SUBMISSIONS} element={<LecturerSubmissionsPage />} />
              <Route path={ROUTES.LECTURER.MILESTONES} element={<LecturerMilestonesPage />} />
            </Route>
          </Route>

          <Route element={<RequireRole allowedRoles={[ROLES.STUDENT]} />}>
            <Route element={<AppShell />}>
              <Route path={ROUTES.STUDENT.HOME} element={<StudentHomePage />} />
              <Route path={ROUTES.STUDENT.REGISTRATIONS} element={<StudentRegistrationsPage />} />
              <Route path={ROUTES.STUDENT.GROUP} element={<StudentGroupPage />} />
              <Route path={ROUTES.STUDENT.SUBMISSIONS} element={<StudentSubmissionsPage />} />
              <Route path={ROUTES.STUDENT.RESULT} element={<StudentResultPage />} />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<Navigate to={ROUTES.ROOT} replace />} />
      </Routes>
    </BrowserRouter>
  );
}
