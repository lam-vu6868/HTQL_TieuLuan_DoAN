# FRONTEND_GUIDE — Kiến trúc & Quy ước Frontend

> **Mục đích:** bàn giao nội bộ. Ai đọc xong (thành viên mới, AI hỗ trợ) có thể dựng trang FE mới mà không phải hỏi lại.
> **Đọc kèm:** `PROJECT_CONTEXT.md` (bối cảnh dự án), `FE_DESIGN.md` (quy ước gốc), và file này (thực tế đã triển khai).
> **Trạng thái:** cập nhật 2026-12-01, sau khi hoàn thành phase "nền + layout + UI kit".

---

## 1. Trạng thái hiện tại

| Phần                                                                          | Trạng thái                       |
| ----------------------------------------------------------------------------- | -------------------------------- |
| Đăng nhập + phân quyền (RequireAuth, RequireRole)                             | ✅ Xong                          |
| Layout `AppShell` (sidebar + responsive + collapse + dark mode)               | ✅ Xong                          |
| Bộ UI component (`components/ui/*`)                                           | ✅ Xong 15 component             |
| Service pattern + react-query + toast                                         | ✅ Xong                          |
| Utils format/error/style/motion                                               | ✅ Xong                          |
| **Các trang nghiệp vụ** (đăng ký đề tài, duyệt, nộp bài, chấm điểm, thống kê) | ⏳ Placeholder — phase tiếp theo |

**Quy ước:** mọi trang nghiệp vụ mới sẽ thay thế `PlaceholderPage` trong `AppRouter.jsx` — chỉ cần đổi `element`.

---

## 2. Stack

| Thư viện                        | Dùng để                                                           |
| ------------------------------- | ----------------------------------------------------------------- |
| React 19                        | Framework                                                         |
| Vite                            | Bundler + dev server (HTTPS)                                      |
| **JavaScript (không TS)**       | Ngôn ngữ                                                          |
| Tailwind 3.4                    | CSS utility                                                       |
| react-router 8 (`react-router`) | Routing (**không** cài `react-router-dom`, dùng package hợp nhất) |
| zustand 5                       | State toàn cục (auth, theme)                                      |
| axios                           | HTTP client                                                       |
| @tanstack/react-query 5         | Fetch/cache/mutation                                              |
| sonner                          | Toast                                                             |
| lucide-react                    | Icon                                                              |
| clsx                            | Ghép class có điều kiện                                           |
| framer-motion                   | Animation (ngoại lệ đã duyệt)                                     |
| @fontsource-variable/inter      | Font Inter (offline)                                              |

**Không dùng:** UI kit (MUI, Ant, shadcn...), form library, dayjs/moment, TypeScript, CSS-in-JS.

---

## 3. Cấu trúc thư mục

```
WEB/FE/
├── src/
│   ├── components/
│   │   ├── ui/                  # 15 component dùng chung
│   │   │   ├── Button.jsx
│   │   │   ├── Input.jsx
│   │   │   ├── Textarea.jsx
│   │   │   ├── Select.jsx
│   │   │   ├── Card.jsx
│   │   │   ├── Badge.jsx
│   │   │   ├── StatusBadge.jsx
│   │   │   ├── Modal.jsx
│   │   │   ├── ConfirmDialog.jsx
│   │   │   ├── DataTable.jsx
│   │   │   ├── Spinner.jsx
│   │   │   ├── EmptyState.jsx
│   │   │   ├── ErrorState.jsx
│   │   │   ├── PageHeader.jsx
│   │   │   ├── FileInput.jsx
│   │   │   └── IconButton.jsx
│   │   ├── layout/
│   │   │   └── AppShell.jsx     # Sidebar + Outlet + responsive + dark mode toggle
│   │   └── PlaceholderPage.jsx  # Tạm thời cho các trang chưa làm
│   ├── constants/
│   │   ├── api.js               # API_BASE_URL + AUTH_ENDPOINTS
│   │   ├── roles.js             # ROLES, ROLE_HOME, ROLE_LABELS
│   │   ├── routes.js            # ROUTES (có route con theo role)
│   │   ├── navigation.js        # NAVIGATION (menu item + icon theo role)
│   │   └── status.js            # REGISTRATION_STATUS, LATE_BADGE
│   ├── pages/
│   │   ├── auth/LoginPage.jsx
│   │   ├── student/StudentHomePage.jsx
│   │   ├── lecturer/LecturerHomePage.jsx
│   │   ├── manager/ManagerHomePage.jsx
│   │   └── ForbiddenPage.jsx
│   ├── routes/
│   │   ├── AppRouter.jsx
│   │   ├── RequireAuth.jsx
│   │   └── RequireRole.jsx
│   ├── services/
│   │   ├── axiosClient.js       # authApi + api (2 instance)
│   │   ├── interceptors.js      # 401 → refresh token dedup
│   │   └── authService.js       # login, logout, refreshSession, bootstrapAuth
│   ├── stores/
│   │   ├── authStore.js         # accessToken, account, status
│   │   └── themeStore.js        # theme light/dark + init + toggle
│   ├── types/auth.js            # JSDoc typedef (chỉ để gợi ý IDE)
│   ├── utils/
│   │   ├── error.js             # getErrorMessage
│   │   ├── format.js            # formatDateTime, formatDate, formatFileSize, isOverdue
│   │   ├── style.js             # baseBorder, baseText, baseBackground, animateSlow
│   │   └── motion.js            # preset fadeIn, slideUp, scaleIn, slideFromLeft
│   ├── App.jsx
│   ├── index.css
│   └── main.jsx
├── index.html                   # có inline script chống nháy sáng→tối
├── tailwind.config.js
├── postcss.config.js
├── vite.config.js               # alias @ → src, HTTPS bằng cert mkcert
└── jsconfig.json
```

---

## 4. Design tokens

### 4.1 Màu — CSS variables trong `src/index.css`

| Token             | Light                     | Dark                      |
| ----------------- | ------------------------- | ------------------------- |
| `--bg`            | `248 250 252` (slate-50)  | `15 23 42` (slate-900)    |
| `--surface`       | `255 255 255`             | `30 41 59` (slate-800)    |
| `--border`        | `226 232 240` (slate-200) | `51 65 85` (slate-700)    |
| `--fg`            | `15 23 42` (slate-900)    | `241 245 249` (slate-100) |
| `--muted`         | `100 116 139`             | `148 163 184`             |
| `--primary`       | `37 99 235` (blue-600)    | `59 130 246` (blue-500)   |
| `--primary-hover` | `29 78 216`               | `96 165 250`              |
| `--success`       | `22 163 74`               | `34 197 94`               |
| `--warning`       | `217 119 6`               | `251 191 36`              |
| `--danger`        | `220 38 38`               | `248 113 113`             |
| `--info`          | `2 132 199`               | `56 189 248`              |

Dùng trong Tailwind qua `tailwind.config.js`: `bg-bg`, `bg-surface`, `text-fg`, `text-muted`, `border-border`, `bg-primary`, `text-danger`, ...

**Alpha**: dùng được `bg-danger/10`, `text-success/80` (nhờ cú pháp `rgb(var(--x) / <alpha-value>)`).

### 4.2 Quy tắc màu

- **Chỉ dùng class theo token.** ❌ Cấm `bg-blue-500`, `text-[#333]`, `style={{ color: ... }}`.
- **Dark mode** đổi qua `useThemeStore.toggleTheme()`. Class `.dark` áp lên `<html>`.
- Màu cứng vẫn được dùng cho **overlay** (`bg-black/40`) và **text trên nền primary** (`text-white`) vì ổn định cả 2 chế độ.

### 4.3 Font, spacing, rounding

| Vị trí               | Class                                   |
| -------------------- | --------------------------------------- |
| Tiêu đề trang        | `text-2xl font-semibold`                |
| Tiêu đề khối/card    | `text-lg font-semibold`                 |
| Nội dung, form, bảng | `text-sm`                               |
| Chú thích, nhãn phụ  | `text-xs text-muted`                    |
| Input/nút            | `rounded-md` hoặc `rounded-lg`          |
| Card/Modal           | `rounded-xl`                            |
| Bóng                 | `shadow-sm` (card), `shadow-lg` (modal) |

**Khoảng cách:** chỉ bội số của 4 (`p-4`, `gap-4`, `space-y-6`). ❌ Cấm `mt-[7px]`, `text-[13px]`.

---

## 5. Bộ UI component (`components/ui/*`)

Tất cả nhận thêm `className` để chỉnh nhẹ bố cục bên ngoài. Import từ `@/components/ui/<Tên>`.

### 5.1 `Button`

```jsx
<Button
  variant="primary|secondary|danger|ghost"
  size="sm|md"
  loading={bool}
  icon={LucideIcon}
  onClick={fn}
  type="button|submit"
>
  Nhãn
</Button>
```

### 5.2 `Input`

```jsx
<Input
  label="Email"
  inputType="email" // hoặc "text", "number"...
  Icon={Mail} // icon lucide bên trái
  isPassword // nếu true → có nút Eye toggle
  value={val}
  onChange={fn}
  placeHolder="..."
  required={false} // false để không hiện dấu * và không validate HTML
  showRequiredMark={false} // ẩn dấu * nhưng vẫn required (dùng cho form login)
  error="Thông báo lỗi" // viền đỏ + text dưới
  hint="Gợi ý"
  invalid // ép viền đỏ thủ công
/>
```

### 5.3 `Textarea`, `Select`

Cùng API `label / required / error / hint / invalid / showRequiredMark`. `Select` nhận thêm `options=[{value, label}]`, `placeholder`.

### 5.4 `Card`

```jsx
<Card title="Tiêu đề" actions={<Button>Thêm</Button>}>
  Nội dung
</Card>
```

### 5.5 `Badge`, `StatusBadge`

```jsx
<Badge tone="neutral|success|warning|danger|info">Text</Badge>

<StatusBadge status="PENDING" isLate={false} />
// Tự map từ REGISTRATION_STATUS trong constants/status.js
// Nếu isLate=true → thêm badge "Nộp trễ"
```

### 5.6 `Modal`

```jsx
<Modal
  open={open}
  onClose={close}
  title="..."
  size="sm|md|lg"
  footer={
    <>
      <Button>Hủy</Button>
      <Button>OK</Button>
    </>
  }
>
  Nội dung
</Modal>
```

Tự động: portal ra body, đóng bằng Esc, click nền mờ, khóa scroll body, animate scale-in.

### 5.7 `ConfirmDialog`

Wrap `Modal` + 2 nút. Dùng cho hành động không undo được (từ chối, nộp bài).

```jsx
<ConfirmDialog
  open={open}
  onClose={close}
  onConfirm={fn}
  title="Xác nhận từ chối"
  message="Bạn chắc chắn?"
  confirmText="Từ chối"
  cancelText="Hủy"
  danger
  loading={mutation.isPending}
/>
```

### 5.8 `DataTable`

```jsx
<DataTable
  columns={[
    { key: "title", header: "Đề tài" },
    { key: "status", header: "Trạng thái", render: (row) => <StatusBadge status={row.status} /> },
    { key: "actions", header: "", className: "text-right", render: (row) => <Button>Duyệt</Button> },
  ]}
  rows={data}
  loading={isLoading}
  emptyText="Chưa có hồ sơ nào"
  rowKey="id"
/>
```

### 5.9 Trạng thái chuẩn

```jsx
<Spinner />
<EmptyState icon={FileX} title="Chưa có dữ liệu" description="..." action={<Button>...</Button>} />
<ErrorState message={getErrorMessage(err)} onRetry={refetch} />
```

**Mọi trang phải đủ 3 trạng thái** (loading / rỗng / lỗi) trước khi render data.

### 5.10 `PageHeader`

```jsx
<PageHeader title="Duyệt đề tài" description="Các hồ sơ đang chờ" actions={<Button>...</Button>} />
```

### 5.11 `FileInput`

```jsx
<FileInput accept=".pdf,.docx" maxSizeMB={10} value={file} onChange={setFile} error={err} />
```

Tự validate size, hiển thị tên file, nút X bỏ chọn.

### 5.12 `IconButton`

```jsx
<IconButton icon={Menu} label="Mở menu" onClick={fn} />
```

Nút vuông 36x36, dùng cho toolbar, header mobile, theme toggle.

---

## 6. Layout — `AppShell`

### 6.1 Cấu trúc

```
┌─────────────┬─────────────────────────────┐
│ Logo        │                             │
│ ───────     │                             │
│ ▸ Nav 1     │        <Outlet />           │
│ ▸ Nav 2     │                             │
│             │                             │
│ (spacer)    │                             │
│ ───────     │                             │
│ [A] email   │                             │
│ Role        │                             │
│ [<][☀][→]   │                             │
└─────────────┴─────────────────────────────┘
```

- **Desktop (≥1024px):** sidebar trái cố định, có nút collapse/expand (thu về `w-16`, chỉ hiện icon). Lưu trạng thái vào `localStorage.sidebar_collapsed`.
- **Mobile (<1024px):** sidebar ẩn, topbar 56px có hamburger + tên app + theme toggle. Bấm hamburger → drawer trượt từ trái (framer-motion), có overlay đen.
- **Auto-đóng drawer** khi đổi route.
- **Page transition:** mỗi route mới fade + slide nhẹ.

### 6.2 Menu theo role

Khai báo ở `constants/navigation.js` → `NAVIGATION[role] = [{ to, label, icon, end? }]`.

**Thêm menu mới = 3 bước:**

1. `constants/routes.js` — thêm route.
2. `constants/navigation.js` — thêm item (icon lucide).
3. `AppRouter.jsx` — thêm `<Route>` trong `<AppShell>` của role tương ứng.

### 6.3 Action buttons cuối sidebar

- Collapse/expand (desktop only)
- Theme toggle (Sun/Moon)
- Đăng xuất (`LogOut`) → gọi `logout()` từ `authService`

---

## 7. State — zustand

### 7.1 `authStore`

```js
const { accessToken, account, status } = useAuthStore();
// status: 'idle' | 'loading' | 'authenticated' | 'unauthenticated'
```

- Access token **chỉ giữ trong RAM** (không localStorage) — tránh XSS.
- Refresh token do BE giữ trong cookie httpOnly.
- Ngoài React (interceptor): `getAccessToken()` đọc trực tiếp không subscribe.

### 7.2 `themeStore`

```js
const theme = useThemeStore((s) => s.theme); // 'light' | 'dark'
const toggle = useThemeStore((s) => s.toggleTheme);
```

- Lưu `localStorage.theme`.
- Lần đầu: đọc system preference (`prefers-color-scheme`).
- `init()` gọi 1 lần ở `main.jsx` — áp class `.dark` trước khi render.
- `index.html` có inline script chống nháy (FOUC) — áp class trước cả khi CSS load.

---

## 8. API layer

### 8.1 `services/axiosClient.js`

Xuất **2 instance**:

```js
import { api, authApi } from "@/services/axiosClient";

// api      → instance nghiệp vụ, tự gắn Bearer token
// authApi  → instance sạch, dùng cho login/refresh/logout
```

**Quan trọng:** `baseConfig` **không set** `Content-Type` mặc định:

- Object → axios tự gắn `application/json`.
- FormData → trình duyệt tự gắn `multipart/form-data; boundary=...`.
- Nếu set default `application/json` → upload file sẽ **lỗi 422**.

### 8.2 `services/interceptors.js`

Tự refresh khi gặp 401:

- Nhiều request 401 cùng lúc → chỉ gọi `/auth/refresh` **1 lần** (dedup).
- Refresh fail → `clearSession()` → ra `/login`.

### 8.3 Service pattern — mỗi router BE = 1 file

```js
// src/services/essayService.js
import { api } from "@/services/axiosClient";

const unwrap = (res) => res.data.data; // AppResponse: { success, message, data, error_code }

export const essayService = {
  listMyRegistrations: () => api.get("/essay/registrations/mine").then(unwrap),
  approve: (id) => api.patch(`/essay/registrations/${id}/approve`).then(unwrap),
  reject: (id, reason) => api.patch(`/essay/registrations/${id}/reject`, { reason }).then(unwrap),
};
```

**Chỉ URL có trong `/openapi.json`** hoặc code BE đưa. Không bịa.

### 8.4 Upload file

```js
const form = new FormData();
form.append("file", file);
api.post(url, form);
// KHÔNG set Content-Type — trình duyệt tự gắn boundary
```

### 8.5 Dùng trong component — react-query

```jsx
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { getErrorMessage } from "@/utils/error";

// ĐỌC
const { data, isLoading, isError, error, refetch } = useQuery({
  queryKey: ["registrations", "mine"],
  queryFn: essayService.listMyRegistrations,
});

// GHI
const qc = useQueryClient();
const approve = useMutation({
  mutationFn: (id) => essayService.approve(id),
  onSuccess: () => {
    toast.success("Đã duyệt đề tài");
    qc.invalidateQueries({ queryKey: ["registrations"] });
  },
  onError: (err) => toast.error(getErrorMessage(err)),
});
```

**Quy ước `queryKey`:** `[tên_tài_nguyên, phạm_vi, ...tham_số]`
Ví dụ: `['registrations', 'pending', sectionId]`, `['submissions', 'mine']`.

**Invalidate rộng hơn cụ thể:** `qc.invalidateQueries({ queryKey: ['registrations'] })` → tự động làm mới mọi list có prefix này.

---

## 9. Routing

### 9.1 Cấu trúc route trong `AppRouter.jsx`

```jsx
<RequireAuth>                        // phải đăng nhập
  <Route element={<RequireRole allowedRoles={[ROLES.STUDENT]} />}>
    <Route element={<AppShell />}>   // layout chung
      <Route path={ROUTES.STUDENT.HOME} element={<StudentHomePage />} />
      <Route path={ROUTES.STUDENT.REGISTRATIONS} element={<... />} />
    </Route>
  </Route>
</RequireRole>
```

### 9.2 Guard

- **`RequireAuth`** — `status !== 'authenticated'` → về `/login`.
- **`RequireRole`** — sai role → về `/403`.
- **`HomeRedirect`** — `/` → tự chuyển về `/student`, `/lecturer`, `/manager` tùy role.

### 9.3 Đường dẫn — luôn dùng hằng số

```js
import { ROUTES } from "@/constants/routes";
navigate(ROUTES.STUDENT.REGISTRATIONS);
```

**Không gõ chuỗi cứng** kiểu `/student/registrations` trong code.

---

## 10. Utils

### 10.1 `format.js`

```js
import { formatDateTime, formatDate, formatFileSize, isOverdue } from "@/utils/format";

formatDateTime(iso); // "01/12/2026 14:30" (giờ VN)
formatDate(iso); // "01/12/2026"
formatFileSize(bytes); // "1.2 MB"
isOverdue(iso); // true nếu hạn đã qua
```

### 10.2 `error.js`

```js
import { getErrorMessage } from "@/utils/error";

getErrorMessage(err); // "Đã có lỗi xảy ra" mặc định
getErrorMessage(err, "Tùy chỉnh"); // fallback tùy chỉnh
```

Đọc `err.response.data.message` (từ BE AppResponse).

### 10.3 `style.js`

```js
import { baseBorder, baseText, baseBackground, baseMuted, animateSlow } from "@/utils/style";
```

Dùng cho input/textarea/select — đồng bộ style.

### 10.4 `motion.js`

```js
import { fadeIn, slideUp, scaleIn, slideFromLeft } from "@/utils/motion";

<motion.div {...slideUp}>...</motion.div>;
```

Preset animation. **Chỉ dùng cho chuyển trạng thái lớn** (modal, drawer, page). Không animate từng element nhỏ (dùng CSS `transition-colors`).

---

## 11. Quy ước

### 11.1 Đặt tên

| Loại              | Convention                                      | Ví dụ                                        |
| ----------------- | ----------------------------------------------- | -------------------------------------------- |
| Component / Trang | `PascalCase.jsx`                                | `Button.jsx`, `StudentRegistrationsPage.jsx` |
| Service           | `camelCase.js`                                  | `essayService.js`, `submissionService.js`    |
| Util              | `camelCase.js`                                  | `format.js`, `error.js`                      |
| Constant          | `camelCase.js` (file), `SCREAMING_SNAKE` (biến) | `routes.js`, `ROLES`                         |
| Store             | `camelCase.js`                                  | `authStore.js`                               |

### 11.2 Import — dùng alias `@/`

```js
import Button from "@/components/ui/Button";
import { ROUTES } from "@/constants/routes";
```

Không dùng `../../../`.

### 11.3 Hiển thị

- **Chữ tiếng Việt có dấu** toàn bộ UI.
- Tên code/field/JSON: tiếng Anh, `snake_case` (theo BE).
- Enum: viết HOA (`PENDING`, `APPROVED`).
- Thời gian: dùng `formatDateTime` (tự đổi sang giờ VN).
- Số: dùng `toLocaleString('vi-VN')` nếu cần.

### 11.4 Toast & lỗi

- **Thành công:** `toast.success('Mô tả ngắn')`.
- **Lỗi từ BE:** `toast.error(getErrorMessage(err))`.
- **Lỗi validate form:** hiển thị inline qua `Input error=...` (không toast).
- **Lỗi nghiệp vụ nặng:** `toast.error(...)` — không chặn submit nếu chưa rõ.

### 11.5 Nút có gọi API — phải `loading`

```jsx
<Button loading={mutation.isPending} onClick={() => mutation.mutate()}>
  Gửi hồ sơ
</Button>
```

Chặn double-click, tránh submit 2 lần.

### 11.6 Hành động không undo

Dùng `ConfirmDialog`:

- Từ chối hồ sơ → phải nhập lý do.
- Nộp bài → xác nhận.
- Xóa → xác nhận.

---

## 12. Cách thêm 1 trang mới — checklist

Ví dụ: thêm trang **"Danh sách hồ sơ của tôi"** cho SV.

**Bước 1 — Route:** thêm vào `constants/routes.js` nếu chưa có.

```js
STUDENT: {
  ...
  MY_REGISTRATIONS: '/student/my-registrations',
}
```

**Bước 2 — Service:** tạo `services/essayService.js` (nếu chưa) hoặc thêm hàm vào file đã có.

```js
export const essayService = {
  listMyRegistrations: () => api.get("/essay/registrations/mine").then((res) => res.data.data),
};
```

**Bước 3 — Trang:** tạo `pages/student/MyRegistrationsPage.jsx` theo template 3 trạng thái:

```jsx
import { useQuery } from "@tanstack/react-query";
import { essayService } from "@/services/essayService";
import { getErrorMessage } from "@/utils/error";
import PageHeader from "@/components/ui/PageHeader";
import Card from "@/components/ui/Card";
import DataTable from "@/components/ui/DataTable";
import Spinner from "@/components/ui/Spinner";
import ErrorState from "@/components/ui/ErrorState";
import EmptyState from "@/components/ui/EmptyState";
import StatusBadge from "@/components/ui/StatusBadge";
import { formatDateTime } from "@/utils/format";

export default function MyRegistrationsPage() {
  const { data, isLoading, isError, error, refetch } = useQuery({
    queryKey: ["registrations", "mine"],
    queryFn: essayService.listMyRegistrations,
  });

  return (
    <div className="space-y-6">
      <PageHeader title="Hồ sơ của tôi" description="Danh sách hồ sơ đăng ký đề tài" />
      {isLoading && <Spinner />}
      {isError && <ErrorState message={getErrorMessage(error)} onRetry={refetch} />}
      {data?.length === 0 && <EmptyState title="Bạn chưa có hồ sơ nào" />}
      {data?.length > 0 && (
        <Card>
          <DataTable
            rowKey="id"
            columns={[
              { key: "title", header: "Đề tài" },
              { key: "status", header: "Trạng thái", render: (r) => <StatusBadge status={r.status} /> },
              { key: "submitted_at", header: "Gửi lúc", render: (r) => formatDateTime(r.submitted_at) },
            ]}
            rows={data}
          />
        </Card>
      )}
    </div>
  );
}
```

**Bước 4 — Đăng ký route trong `AppRouter.jsx`:**

```jsx
<Route path={ROUTES.STUDENT.MY_REGISTRATIONS} element={<MyRegistrationsPage />} />
```

**Bước 5 — Nếu cần menu:** thêm vào `constants/navigation.js`:

```js
{ to: ROUTES.STUDENT.MY_REGISTRATIONS, label: 'Hồ sơ của tôi', icon: FileText },
```

**Xong.** Không sửa file nào khác.

---

## 13. Ghi chú / gotchas

### 13.1 `axiosClient` không set `Content-Type` default

Đã cố ý bỏ để **upload file hoạt động**. Khi gọi JSON, axios tự gắn `application/json`. Khi gọi FormData, trình duyệt tự gắn multipart. **Đừng thêm lại** `headers: { "Content-Type": "application/json" }`.

### 13.2 Ngoại lệ được duyệt so với `FE_DESIGN.md`

2 thứ **có trong code nhưng không có trong FE_DESIGN gốc**:

- **`framer-motion`** — thêm animation (drawer, modal, page transition, login entrance).
- **Dark mode** — toggle light/dark (FE_DESIGN gốc ghi "chỉ light").

Nếu cần **cắt** để bám sát spec gốc (ví dụ trước demo), liên hệ người setup — revert nhanh.

### 13.3 Icon password: `EyeOff` thay `EyeClosed`

Code dùng `EyeOff` (chắc chắn có trong `lucide-react` mọi version). Nếu version cụ thể có `EyeClosed` thì đổi lại tùy ý.

### 13.4 `PlaceholderPage` có padding riêng

Hiện các trang chưa làm đang là `PlaceholderPage` với `p-8`. Trong `AppShell` content đã có `p-6` → tổng padding hơi lớn. Khi thay bằng trang thật thì hết vấn đề.

### 13.5 Bật/tắt `reducedMotion`

`main.jsx` bọc `<MotionConfig reducedMotion="user">` — nếu user bật OS setting "giảm chuyển động", animation translate/scale tự tắt. Không cần làm gì thêm.

### 13.6 StrictMode

Đang dùng `<StrictMode>` (dev). Nếu thấy API bị gọi 2 lần ở dev → bình thường, do React StrictMode double-invoke effect. Production không bị.

---

## 14. Liên hệ / phân công

| Người                               | Phần                                                                              |
| ----------------------------------- | --------------------------------------------------------------------------------- |
| **Nguyễn Tuấn Anh - chân chạy vặt** | FE chính + nền tảng (guide này). Trang đăng ký đề tài, nhóm, nộp bài, duyệt (GV). |
| **Lý Lâm Vũ - Sếp**                 | FE phụ (chấm điểm, thống kê, đăng ký Đồ án) + BE chính.                           |

**Chung:** đọc guide này trước khi code, tuân thủ mục 4, 11. Thắc mắc thì hỏi, đừng đoán.
