const TZ = "Asia/Ho_Chi_Minh";

export const formatDateTime = (iso) =>
  iso ? new Date(iso).toLocaleString("vi-VN", { timeZone: TZ, dateStyle: "short", timeStyle: "short" }) : "—";

export const formatDate = (iso) => (iso ? new Date(iso).toLocaleDateString("vi-VN", { timeZone: TZ }) : "—");

export const formatFileSize = (bytes) => {
  if (!bytes && bytes !== 0) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
};

export const isOverdue = (iso) => !!iso && new Date(iso) < new Date();
