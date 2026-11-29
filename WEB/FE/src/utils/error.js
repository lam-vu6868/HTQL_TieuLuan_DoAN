// WEB\FE\src\utils\error.js
export function getErrorMessage(error, fallback = "Đã có lỗi xảy ra") {
  const message = error?.response?.data?.message;
  if (message) return message;
  if (error?.request && !error.response) return "Không kết nối được máy chủ";
  return fallback;
}