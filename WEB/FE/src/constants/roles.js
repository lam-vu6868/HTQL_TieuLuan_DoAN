// Khớp với enum Role trong BE (app/models/enums.py)
export const ROLES = Object.freeze({
  MANAGER: "MANAGER",
  LECTURER: "LECTURER",
  STUDENT: "STUDENT",
});

// Trang chủ của từng role, dùng khi đăng nhập xong hoặc bị chặn quyền
export const ROLE_HOME = Object.freeze({
  [ROLES.MANAGER]: "/manager",
  [ROLES.LECTURER]: "/lecturer",
  [ROLES.STUDENT]: "/student",
});

// Nhãn hiển thị trên giao diện
export const ROLE_LABELS = Object.freeze({
  [ROLES.MANAGER]: "Quản lý",
  [ROLES.LECTURER]: "Giảng viên",
  [ROLES.STUDENT]: "Sinh viên",
});