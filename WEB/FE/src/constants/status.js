// Khớp enum Status trong BE/app/models/enums.py
export const REGISTRATION_STATUS = {
  DRAFT: { label: "Nháp", tone: "neutral" },
  PENDING: { label: "Chờ duyệt", tone: "warning" },
  APPROVED: { label: "Đã duyệt", tone: "success" },
  REJECTED: { label: "Bị từ chối", tone: "danger" },
};

export const LATE_BADGE = { label: "Nộp trễ", tone: "danger" };
