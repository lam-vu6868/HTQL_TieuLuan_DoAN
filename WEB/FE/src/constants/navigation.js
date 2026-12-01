import {
  LayoutDashboard,
  FileText,
  Users,
  Upload,
  Trophy,
  ClipboardCheck,
  ClipboardList,
  CalendarClock,
  BarChart3,
} from "lucide-react";
import { ROUTES } from "./routes";
import { ROLES } from "./roles";

export const NAVIGATION = {
  [ROLES.STUDENT]: [
    { to: ROUTES.STUDENT.HOME, label: "Trang chủ", icon: LayoutDashboard, end: true },
    { to: ROUTES.STUDENT.REGISTRATIONS, label: "Đăng ký đề tài", icon: FileText },
    { to: ROUTES.STUDENT.GROUP, label: "Nhóm của tôi", icon: Users },
    { to: ROUTES.STUDENT.SUBMISSIONS, label: "Nộp bài", icon: Upload },
    { to: ROUTES.STUDENT.RESULT, label: "Kết quả", icon: Trophy },
  ],
  [ROLES.LECTURER]: [
    { to: ROUTES.LECTURER.HOME, label: "Trang chủ", icon: LayoutDashboard, end: true },
    { to: ROUTES.LECTURER.REGISTRATIONS, label: "Duyệt đề tài", icon: ClipboardCheck },
    { to: ROUTES.LECTURER.SUBMISSIONS, label: "Bài nộp & điểm", icon: ClipboardList },
    { to: ROUTES.LECTURER.MILESTONES, label: "Mốc thời gian", icon: CalendarClock },
  ],
  [ROLES.MANAGER]: [
    { to: ROUTES.MANAGER.HOME, label: "Trang chủ", icon: LayoutDashboard, end: true },
    { to: ROUTES.MANAGER.STATISTICS, label: "Thống kê", icon: BarChart3 },
  ],
};
