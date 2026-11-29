#!/usr/bin/env bash
# scaffold.sh — tạo khung thư mục + file rỗng cho dự án FE
# Đặt tại: <FE-root>/scaffold.sh  (cùng cấp package.json)
# Chạy:    bash scaffold.sh
# Đặc điểm: idempotent — chạy lại không ghi đè file đã có.

set -euo pipefail

SRC="src"

if [ ! -f "package.json" ] || [ ! -d "$SRC" ]; then
  echo "❌ Không tìm thấy package.json hoặc src/ ở thư mục hiện tại."
  echo "   Hãy 'cd' vào thư mục gốc FE rồi chạy lại: bash scaffold.sh"
  exit 1
fi

# ---------- 1. Tạo thư mục ----------
DIRS=(
  "$SRC/api"
  "$SRC/stores"
  "$SRC/constants"
  "$SRC/types"
  "$SRC/utils"
  "$SRC/routes"
  "$SRC/pages"
  "$SRC/pages/auth"
  "$SRC/pages/manager"
  "$SRC/pages/lecturer"
  "$SRC/pages/student"
  "$SRC/components"
)

echo "📁 Tạo thư mục..."
for d in "${DIRS[@]}"; do
  mkdir -p "$d"
  # Giữ thư mục rỗng trong git
  [ -e "$d/.gitkeep" ] || : > "$d/.gitkeep"
done

# ---------- 2. Tạo file rỗng ----------
FILES=(
  "$SRC/api/client.js"
  "$SRC/api/authApi.js"
  "$SRC/stores/authStore.js"
  "$SRC/constants/roles.js"
  "$SRC/constants/routes.js"
  "$SRC/types/auth.js"
  "$SRC/utils/getErrorMessage.js"
  "$SRC/routes/RequireAuth.jsx"
  "$SRC/routes/RequireRole.jsx"
  "$SRC/routes/AppRouter.jsx"
  "$SRC/pages/auth/LoginPage.jsx"
  "$SRC/pages/ForbiddenPage.jsx"
)

echo "📄 Tạo file rỗng..."
for f in "${FILES[@]}"; do
  if [ -e "$f" ]; then
    echo "  • giữ nguyên  $f"
  else
    : > "$f"
    echo "  ✓ tạo mới    $f"
  fi
done

echo ""
echo "✅ Hoàn tất. Cấu trúc:"
if command -v tree >/dev/null 2>&1; then
  tree -a -L 3 "$SRC"
else
  find "$SRC" -maxdepth 3 -not -path '*/node_modules/*' | sort | sed "s|^|  |"
fi