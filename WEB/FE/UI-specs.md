# UI Spec — Hệ thống Quản lý Tiểu luận & Đồ án (HTTT07)

> Tài liệu mô tả UI cho AI/người đọc hiểu giao diện qua chữ (không cần ảnh).
> Tech stack: React + Vite, Tailwind, react-query, framer-motion, sonner (toast).
> 3 vai trò: `student` / `lecturer` / `manager`.

## 0. Quy ước chung

### Component dùng chung (tên → mô tả)

- `PageHeader`: title + description + vùng `actions` (nút góc phải).
- `Card`: khối nền `surface`, viền `border`, bo góc; props: `title`, `actions` (góc phải), body.
- `DataTable`: bảng dữ liệu, props: `rows`, `columns` (key / header / render / className), `rowKey`, `emptyText`.
- `Badge`: nhãn màu nhỏ — tone ∈ `info | neutral | success | warning | danger`.
- `StatusBadge`: badge map từ `status` (PENDING → warning, APPROVED → success, REJECTED → danger).
- `Button`: variants `primary | secondary | ghost | danger`; props: `size` (sm), `icon` (lucide), `loading`, `disabled`.
- `Input` / `Select` / `Textarea` / `FileInput`: có `label`, `placeHolder`, `error`, `required`.
- `Modal`: hộp thoại, props: `title`, `size` (sm/md/lg), `footer`, `open`, `onClose`.
- `ConfirmDialog`: hộp xác nhận, props: `title`, `message`, `confirmText`, `danger`, `loading`.
- `EmptyState`: icon + title + description (+ action button tùy chọn).
- `ErrorState`: message + nút Retry.
- `Spinner`: loading indicator.

### Trạng thái chuẩn của 1 trang

1. `isLoading` → `<Spinner />`
2. `isError` → `<ErrorState message=... onRetry=refetch />`
3. `data.length === 0` → `<EmptyState />`
4. Có dữ liệu → hiển thị Card + DataTable + Modal/ConfirmDialog
5. Toast (`sonner`) cho mọi hành động thành công/thất bại.

### Màu / tone ngữ nghĩa

- primary: hành động chính, active tab, số liệu "lớp học phần".
- success: đạt, đã duyệt, đúng hạn, đã công bố.
- warning: chờ duyệt, chưa nộp, chưa công bố, chờ công bố.
- danger: từ chối, quá hạn, không đạt, nộp trễ, xóa.
- info: Tiểu luận, nhóm trưởng, mốc cuối, thông tin trung tính.
- neutral: Đồ án, thành viên, chưa gửi.

### Quy ước hiển thị

- Ngày giờ: format `dd/MM/yyyy HH:mm` (helper `formatDateTime`).
- Sinh viên: `{student_code} — {full_name}`.
- Giảng viên: `{lecturer_code} — {full_name}`.
- Lớp học phần: `{section_code} — {course_name}`.
- Đợt Đồ án: `{period_code} — {period_name}`.
- Nhóm: `{group_name}` hoặc `"Cá nhân"` nếu không có.

### Route map

| Route                     | Trang                     | Role     |
| ------------------------- | ------------------------- | -------- |
| `/login`                  | LoginPage                 | public   |
| `/403`                    | ForbiddenPage             | mọi role |
| `/student/home`           | StudentHomePage           | student  |
| `/student/registrations`  | StudentRegistrationsPage  | student  |
| `/student/group`          | StudentGroupPage          | student  |
| `/student/submissions`    | StudentSubmissionsPage    | student  |
| `/student/result`         | StudentResultPage         | student  |
| `/lecturer/home`          | LecturerHomePage          | lecturer |
| `/lecturer/registrations` | LecturerRegistrationsPage | lecturer |
| `/lecturer/submissions`   | LecturerSubmissionsPage   | lecturer |
| `/lecturer/milestones`    | LecturerMilestonesPage    | lecturer |
| `/manager/home`           | ManagerHomePage           | manager  |
| `/manager/statistics`     | ManagerStatisticsPage     | manager  |

---

## 1. Layout & Auth

### 1.1 AppShell — layout bọc mọi trang sau đăng nhập

**Mục đích:** khung ứng dụng: sidebar điều hướng theo role, đổi sáng/tối, đăng xuất, responsive mobile.
**Vai trò:** dùng chung (menu khác nhau theo `NAVIGATION[role]`).

**Bố cục:**

- **Desktop (≥ lg):** sidebar trái cố định + vùng nội dung phải (`max-w-6xl`, padding 6).
- **Mobile (< lg):** top bar cao 14 (nút mở menu • tiêu đề "HTTT07" • nút đổi theme) + drawer trượt từ trái.

**Sidebar:**

- Trạng thái thu gọn lưu `localStorage` (`sidebar_collapsed`): rộng 64px khi thu / 256px khi mở.
- **Header:** logo vuông chữ "H" + "HTTT07" + subtitle "Quản lý Tiểu luận & Đồ án" (ẩn khi thu gọn).
- **Nav:** danh sách item theo role (icon + label). Item active: nền `primary/10` + chữ primary. Khi thu gọn: chỉ icon + tooltip label.
- **Footer:** avatar tròn chữ cái đầu + tên hiển thị (`full_name || email`) + dòng phụ `ROLE_LABELS[role] • email` (ẩn khi thu gọn); hàng nút: [Thu gọn/Mở rộng] [Đổi sáng/tối] [Đăng xuất].

**Drawer mobile:** overlay `bg-black/40`, drawer rộng 256px trượt từ trái (~0.2s tween), nút X góc trên phải; tự đóng khi đổi route hoặc bấm overlay. Nội dung dùng lại sidebar (không thu gọn).

**Hành động:**

- Click item nav → `NavLink`, đóng drawer mobile.
- Theme toggle → đảo `light/dark`.
- "Đăng xuất" → `logout()`.
- Thu gọn/mở rộng → toggle `collapsed`, lưu localStorage.

**Trạng thái:** chưa có `account` → render `null`. Chuyển route có animation fade + slide y 4px→0 (~0.2s).

---

### 1.2 LoginPage — `/login`

**Mục đích:** đăng nhập email + mật khẩu, redirect theo role sau khi xác thực.
**Vai trò:** public.

**Bố cục:** 2 cột trên desktop (≥ lg); 1 cột giữa màn hình trên mobile.

- **Cột trái — brand panel** (ẩn < lg): nền primary; logo vuông "H" lớn • "HTTT07" • "Hệ thống quản lý Tiểu luận & Đồ án" • "Đại học Bình Dương".
- **Cột phải — form card** (max-w-sm, nền surface, bo góc, shadow nhẹ). Trên mobile có logo "H" nhỏ phía trên tiêu đề.

**Form:**

- Title "Đăng nhập" + subtitle "Vui lòng nhập thông tin tài khoản".
- Input **Email** (icon Mail, type email, placeholder `you@example.com`).
- Input **Mật khẩu** (icon Lock, placeholder `••••••••`, hiển thị lỗi dưới field này).
- Button **"Đăng nhập"** full-width, có loading state.
- Note nhỏ: "Liên hệ quản trị viên nếu quên mật khẩu".

**Hành động:** submit → `login({email, password})` → thành công: `Navigate` tới `ROLE_HOME[role]`; lỗi: message dưới field Password (fallback "Đăng nhập thất bại").

**Trạng thái:**

- `status ∈ {idle, loading}` → màn hình "Đang tải..." giữa trang.
- `authenticated` → redirect ngay theo role.
- Đang submit → nút disable.

---

## 2. Nhóm Sinh viên (student)

### 2.1 StudentHomePage — `/student/home`

**Mục đích:** dashboard tổng quan: lớp học phần, hồ sơ đề tài, mốc nộp Đồ án, điểm đã công bố.

**Bố cục:** PageHeader + 4 stat cards + 2 Card cột đôi (lg).

**PageHeader:**

- Title: `Xin chào, {full_name || email}`
- Description: "Tổng quan tiến độ Tiểu luận, Đồ án tốt nghiệp, mốc nộp và kết quả của bạn"
- Actions: [Button "Đăng ký đề tài" (FileText)] → `/student/registrations`; [Button secondary "Nộp bài" (Upload)] → `/student/submissions`

**4 stat cards** (icon góc phải, số lớn, phụ đề nhỏ):
| Card | Icon | Số | Phụ đề | Tone |
|---|---|---|---|---|
| Lớp học phần | BookOpen | `sections.length` | "{n} lớp đang mở đăng ký" | primary |
| Hồ sơ đã duyệt | FileText | `approvedCount` | "{projectRegs} hồ sơ Đồ án • {essayRegs} hồ sơ Tiểu luận" | success |
| Mốc nộp Đồ án | CalendarClock | `milestones.length` | "{n} mốc quá hạn chưa nộp" hoặc "Không có mốc quá hạn" | warning |
| Điểm đã công bố | Trophy | `results.length` | "{n} kết quả đạt" | info |

**Card trái — "Mốc nộp Đồ án của tôi":**

- Action: Button ghost "Nộp bài" (ArrowRight) → `/student/submissions`
- Empty: "Chưa có mốc nộp Đồ án" / "Mốc nộp sẽ hiện ra sau khi đề xuất Đồ án của bạn được duyệt và GVHD thiết lập."
- DataTable: **Mốc** (`milestone_name` + phụ "Hạn: {deadline}") | **Trạng thái** (phải): `has_submission` → success "Đã nộp" / danger "Nộp trễ"; `is_overdue` → danger "Quá hạn"; còn lại warning "Chưa nộp".

**Card phải — "Hồ sơ Đồ án & Điểm gần đây":**

- Action: Button ghost "Xem kết quả" (ArrowRight) → `/student/result`
- Empty (khi projectRegs & results đều rỗng): "Chưa có hồ sơ Đồ án hay điểm nào" + Button "Đăng ký ngay".
- Danh sách item (không phải bảng):
  - ProjectReg: box border — `topic_title` (truncate) + phụ "Đồ án {period_code} • GV: {proposed_lecturer.full_name ?? 'Chưa rõ'}" + StatusBadge bên phải.
  - Result: box border — `topic_title` + phụ "Điểm: {score} (Ngưỡng {pass_threshold})" + Badge success "Đạt" / danger "Không đạt".

**Trạng thái:** loading spinner; error + Retry (refetch cả 5 query).
**Điều hướng:** `/student/registrations`, `/student/submissions`, `/student/result`.

---

### 2.2 StudentRegistrationsPage — `/student/registrations`

**Mục đích:** đăng ký đề tài Tiểu luận (theo lớp) và Đồ án (theo đợt); sửa & gửi lại khi bị từ chối.

**PageHeader:**

- Title: "Đăng ký đề tài"
- Description: "Gửi đề xuất đề tài Tiểu luận theo lớp học phần hoặc Đồ án tốt nghiệp theo đợt"
- Action: [Button "Đăng ký Tiểu luận" / "Đăng ký Đồ án" (Plus)] — label đổi theo tab hiện tại.

**Thanh tab:** 2 nút tab "Tiểu luận ({count})" / "Đồ án tốt nghiệp ({count})", active variant primary.

**Khối thông tin lớp/đợt đang mở** (theo tab):

- **Tab ESSAY — Card "Lớp học phần của bạn"**, grid 2 cột, mỗi card con:
  - Header: `{section_code} — {course_name}` + Badge success "Đang mở ĐK" / danger "Hết hạn ĐK"
  - Dòng 1: "GV phụ trách: {lecturer_name} • Nhóm {min}–{max} SV • Chấm: {Chung nhóm | Riêng từng SV}"
  - Dòng 2: "Hạn ĐK: {registration_deadline} • Hạn nộp: {submission_deadline}"
- **Tab PROJECT — Card "Đợt Đồ án tốt nghiệp"**, grid 2 cột, mỗi card con:
  - Header: `{period_code} — {period_name}` + Badge success "Đang mở ĐK" / danger "Đã đóng"
  - Dòng: "HK{semester} ({academic_year}) • Mở từ {registration_start_at} đến {registration_deadline}"

**Card danh sách hồ sơ** (title: "Danh sách hồ sơ Tiểu luận trong lớp" / "Hồ sơ Đồ án của tôi"):

- Empty: "Chưa có hồ sơ ... nào" + Button "Gửi đề tài ngay".
- DataTable (cột khác nhau theo tab):
  - **ESSAY:** Đề tài (`topic_title`) | Nhóm (`group_name ?? "Cá nhân"`) | Trưởng nhóm / SV (`{student_code} — {full_name}` + Badge info "Trưởng nhóm" nếu có `group_name`) | Trạng thái (StatusBadge) | [Xem chi tiết (secondary, Eye)]
  - **PROJECT:** Đề tài Đồ án (`topic_title`) | Đợt (`period_code`) | Trạng thái (StatusBadge) | [Xem chi tiết (secondary, Eye)]

**Modal "Đăng ký đề tài Tiểu luận / Đồ án tốt nghiệp":**

- ESSAY: Select "Lớp học phần" (`{section_code} — {course_name}` + " (Đã đóng)" nếu closed).
- PROJECT: Select "Đợt Đồ án" (`{period_code} — {period_name}`) + Select "Giảng viên hướng dẫn đề xuất" (`{lecturer_code} — {full_name}`).
- Input "Tên đề tài" (placeholder "Nhập tên đề tài đề xuất").
- Textarea "Mô tả ngắn gọn" (placeholder "Mục tiêu, phạm vi và công nghệ dự kiến").
- Error inline (formError) màu danger.
- Footer: [Hủy] [Gửi hồ sơ].
- Validate: thiếu scope/title/description → "Vui lòng nhập đầy đủ thông tin bắt buộc."; PROJECT thiếu GV → "Vui lòng chọn giảng viên hướng dẫn đề xuất."

**Modal "Sửa và gửi lại hồ sơ bị từ chối":**

- Nếu có `rejection_reason`: box đỏ (danger/10) "Lý do từ chối trước đó: ...".
- PROJECT: Select "Giảng viên hướng dẫn đề xuất (có thể đổi)".
- Input "Tên đề tài" (placeholder "Nhập tên đề tài mới").
- Textarea "Mô tả" (placeholder "Cập nhật mô tả theo góp ý của giảng viên").
- Footer: [Hủy] [Gửi lại].

**Modal "Chi tiết hồ sơ {Tiểu luận|Đồ án}"** (size lg):

- `<dl>` 2 cột: Tên đề tài (span 2) • Nhóm (ESSAY) / Đợt (PROJECT) • Lớp học phần (ESSAY) / Giảng viên đề xuất (PROJECT) • Người gửi (`{student_code} — {full_name}`) • Trạng thái (StatusBadge) • Gửi lúc (`submitted_at`) • Mô tả (pre-wrap) • nếu có `rejection_reason`: box đỏ "Lý do từ chối".
- Footer: nếu `row.can_resubmit` → [Button primary "Sửa & gửi lại" (RotateCcw)]; luôn có [Đóng].

**Hành động & toast:**

- Gửi mới ESSAY → "Gửi hồ sơ Tiểu luận thành công".
- Gửi mới PROJECT → "Gửi đề xuất Đồ án thành công".
- Gửi lại → "Đã gửi lại hồ sơ Tiểu luận/Đồ án".
- Lỗi → toast error.

**Trạng thái:** loading; error + Retry; empty từng tab.

---

### 2.3 StudentGroupPage — `/student/group`

**Mục đích:** xem nhóm Tiểu luận hiện tại trong lớp, tạo nhóm mới (làm nhóm trưởng), thêm thành viên bằng mã SV.

**PageHeader:**

- Title: "Nhóm Tiểu luận của tôi"
- Description: "Tạo nhóm trong lớp học phần và thêm thành viên cùng lớp bằng mã sinh viên"

**Card chọn lớp:** Select "Chọn lớp học phần" — options `{section_code} — {course_name} (Tối đa {max_members} SV/nhóm)`.

**Trạng thái theo ngữ cảnh:**

- Chưa có lớp: EmptyState (icon Users) "Bạn chưa được xếp vào lớp học phần nào".
- Chưa có nhóm trong lớp: EmptyState "Bạn chưa tham gia nhóm nào trong lớp này" / "Bạn có thể tự tạo nhóm mới (làm nhóm trưởng) hoặc chờ nhóm trưởng khác thêm bằng mã sinh viên." + action Button "Tạo nhóm mới".

**Card nhóm** (khi có nhóm):

- Title: `{group_name} ({members.length}/{max_members} thành viên)`.
- Actions (phải): StatusBadge nếu có `registration_status`, ngược lại Badge neutral "Chưa gửi đề tài".
- DataTable thành viên: **Mã SV** | **Họ tên** | **Vai trò** (`is_leader` → Badge info "👑 Nhóm trưởng" (icon Crown); còn lại → Badge neutral "Thành viên").
- **Form thêm thành viên** (chỉ hiện khi `can_edit_members`): Input "Thêm thành viên cùng lớp" (placeholder "Nhập mã sinh viên (vd: SV006)") + Button "Thêm thành viên" (UserPlus) — disabled khi `members.length >= max_members`.
- Nếu không `can_edit_members`: note "Danh sách thành viên đã khóa vì nhóm đang có hồ sơ chờ duyệt hoặc đã duyệt."

**Modal "Tạo nhóm Tiểu luận mới"** (size sm): Input "Tên nhóm" (placeholder "Ví dụ: Nhóm 2"); Footer: [Hủy] [Tạo nhóm].

**Hành động:** tạo nhóm → toast "Tạo nhóm thành công"; thêm thành viên → toast "Đã thêm thành viên vào nhóm".

**Trạng thái:** loading; error + Retry.

---

### 2.4 StudentSubmissionsPage — `/student/submissions`

**Mục đích:** xem mốc/hạn nộp theo hồ sơ đã duyệt, upload/thay file, tải file, xem nhận xét GV.

**PageHeader:**

- Title: "Nộp báo cáo"
- Description: "Theo dõi hạn nộp, tải lên hoặc thay thế file báo cáo và xem nhận xét của giảng viên"

**Card chọn hồ sơ:**

- Select "Chọn hồ sơ đã được duyệt" — options gộp ESSAY + PROJECT status=APPROVED:
  - `[Tiểu luận] {topic_title}` + ` ({group_name})` nếu có.
  - `[Đồ án] {topic_title} ({period_code})`.
- Empty (chưa có hồ sơ approved): "Chưa có hồ sơ nào được duyệt" / "Bạn chỉ có thể nộp báo cáo sau khi đề tài Tiểu luận hoặc Đồ án được giảng viên duyệt."

**Danh sách Card mốc nộp** (mỗi mốc 1 Card):

- Title: `Mốc {sequence_no}: {milestone_name}`.
- Actions (phải): Badge info "Mốc cuối" nếu `is_final`; Badge trạng thái:
  - có submission → success "Đã nộp đúng hạn" / danger "Đã nộp (Trễ hạn)".
  - `is_overdue` → danger "Quá hạn".
  - còn lại → warning "Chưa nộp".
- Body:
  - Dòng "Hạn nộp: **{deadline}**".
  - Nếu đã có submission: box border gồm — `original_filename` + phụ "Nộp lúc: {submitted_at}" + Button secondary "Tải file" (Download); nếu có feedback: divider + "Nhận xét của giảng viên:" (đậm) + nội dung.
  - Hàng upload: FileInput (accept `.pdf,.doc,.docx,.zip,.rar`, max 10MB) + Button primary "Nộp bài" / "Thay file mới" (Upload) — disabled khi chưa chọn file.

**ConfirmDialog nộp/thay file:**

- Title động: "Xác nhận thay file báo cáo" / "Xác nhận nộp bài".
- Message: `Bạn chắc chắn muốn nộp file "{file.name}" cho "{milestoneName}"?`
- Confirm: "Xác nhận nộp".

**Hành động:**

- Upload → toast "Nộp bài thành công" hoặc "Nộp bài thành công (nộp trễ hạn)" nếu `is_late`.
- Tải file → lỗi: toast "Không thể tải file".

**Trạng thái:**

- loading regs/slots; error + Retry.
- Empty khi GV chưa thiết lập mốc: "Giảng viên chưa thiết lập mốc nộp" / "Vui lòng chờ giảng viên hướng dẫn tạo mốc nộp cho Đồ án của bạn."

---

### 2.5 StudentResultPage — `/student/result`

**Mục đích:** xem điểm đã được Quản lý công bố (chỉ PUBLISHED).

**PageHeader:**

- Title: "Kết quả của tôi"
- Description: "Hiển thị điểm Tiểu luận và Đồ án tốt nghiệp sau khi Quản lý duyệt công bố"

**Card "Bảng điểm đã công bố":**
DataTable:

- **Loại**: Badge info "Tiểu luận" / neutral "Đồ án"
- **Đề tài**: `topic_title` + phụ `scope_name`
- **Điểm**: `score` (font-semibold)
- **Ngưỡng đạt**: `pass_threshold`
- **Kết luận**: Badge success "Đạt" / danger "Không đạt"
- **Công bố lúc**: `published_at`

**Empty:** icon Trophy — "Chưa có điểm nào được công bố" / "Điểm của bạn sẽ xuất hiện tại đây ngay sau khi giảng viên chấm và Quản lý duyệt công bố."

**Trạng thái:** loading; error + Retry.

---

## 3. Nhóm Giảng viên (lecturer)

### 3.1 LecturerHomePage — `/lecturer/home`

**Mục đích:** dashboard tổng quan: lớp phụ trách, hồ sơ chờ duyệt, SV Đồ án đang hướng dẫn.

**Bố cục:** PageHeader + 4 stat cards + 2 Card cột đôi (lg).

**PageHeader:**

- Title: `Xin chào, {full_name || email}`
- Description: "Tổng quan lớp Tiểu luận phụ trách, hồ sơ chờ duyệt và sinh viên Đồ án đang hướng dẫn"
- Actions: [Button "Duyệt đề tài ({pendingCount})" (ClipboardCheck)] → `/lecturer/registrations`; [Button secondary "Chấm điểm" (ClipboardList)] → `/lecturer/submissions`

**4 stat cards:**
| Card | Icon | Số | Phụ đề | Tone |
|---|---|---|---|---|
| Lớp học phần | BookOpen | `sections.length` | "Đang phụ trách Tiểu luận" | primary |
| Hồ sơ chờ duyệt | ClipboardCheck | `pendingList.length` | "Cần xử lý duyệt / từ chối" | warning |
| SV hướng dẫn Đồ án | Users | `assignments.length` | "Đã nhận làm GVHD chính thức" | info |
| Hồ sơ đã duyệt | ClipboardList | `approvedCount` | "Tiểu luận & Đồ án" | success |

**Card trái — "Hồ sơ đang chờ duyệt":**

- Action: Button ghost "Xử lý ngay" (ArrowRight) → `/lecturer/registrations`
- Empty: "Không có hồ sơ nào chờ duyệt" / "Tất cả đề xuất gửi tới bạn đã được xử lý."
- DataTable (gộp ESSAY + PROJECT status=PENDING):
  - **Đề tài**: Badge loại (info "Tiểu luận" / neutral "Đồ án") + `topic_title`; phụ `{student_code} — {full_name} • {submitted_at}`
  - **Trạng thái** (phải): StatusBadge

**Card phải — "Sinh viên Đồ án đang hướng dẫn":**

- Action: Button ghost "Quản lý mốc" (CalendarClock) → `/lecturer/milestones`
- Empty: "Chưa có sinh viên Đồ án nào" / "Duyệt đề xuất Đồ án để nhận làm giảng viên hướng dẫn."
- DataTable `assignments`:
  - **Sinh viên**: `{student_code} — {student_name}`; phụ `topic_title ?? period_name`
  - **Đợt** (phải): Badge neutral `period_code`

**Trạng thái:** loading; error + Retry (refetch cả 4 query).
**Điều hướng:** `/lecturer/registrations`, `/lecturer/submissions`, `/lecturer/milestones`.

---

### 3.2 LecturerRegistrationsPage — `/lecturer/registrations`

**Mục đích:** duyệt / từ chối hồ sơ đề tài (Tiểu luận + Đồ án) gửi tới GV.

**PageHeader:**

- Title: "Duyệt đề tài"
- Description: "Xét duyệt hoặc từ chối hồ sơ Tiểu luận thuộc lớp phụ trách và đề xuất Đồ án gửi tới bạn"

**Thanh tab + lọc (border-b):**

- Trái: 2 nút tab "Tiểu luận ({count})" / "Đồ án tốt nghiệp ({count})" — active variant primary.
- Phải: Select lọc trạng thái (rộng ~224px): Tất cả trạng thái / Chờ duyệt / Đã duyệt / Bị từ chối.

**Card danh sách** (title động: "Hồ sơ Tiểu luận" / "Đề xuất Đồ án tốt nghiệp"):
DataTable:

- **Đề tài**: `topic_title` (font-medium)
- **Sinh viên gửi**: `{student_code} — {full_name}`
- **Trạng thái**: StatusBadge
- **Actions** (phải): Button secondary "Xem chi tiết" (Eye)

**Empty:** "Không có hồ sơ nào" / "Thử đổi bộ lọc trạng thái hoặc chuyển sang tab khác."

**Modal "Chi tiết hồ sơ {Tiểu luận|Đồ án}"** (size lg):

- `<dl>` 2 cột: Tên đề tài (span 2) • Lớp học phần (ESSAY) / Đợt (PROJECT: `period_code — period_name`) • Nhóm (ESSAY: `group_name ?? "Cá nhân"`) / Giảng viên đề xuất (PROJECT: `lecturer_code — full_name`) • Sinh viên gửi (`student_code — full_name`) • Trạng thái (StatusBadge) • Gửi lúc (`submitted_at`) • Duyệt lúc (`reviewed_at`, chỉ hiện nếu có) • Mô tả (pre-wrap) • nếu có `rejection_reason`: box đỏ "Lý do từ chối".
- Footer: [Đóng] + nếu `status === PENDING` thì thêm [Từ chối (danger, X)] và [Duyệt (primary, Check)].

**ConfirmDialog "Xác nhận duyệt đề tài":**

- Message động: ESSAY → `Duyệt đề tài Tiểu luận "{title}"?`; PROJECT → `Duyệt đề tài Đồ án "{title}" và nhận làm GVHD cho sinh viên {submitter.full_name}?`
- Confirm: "Xác nhận duyệt".

**Modal "Từ chối hồ sơ đề tài"** (size sm):

- Dòng "Đề tài: {topic_title}".
- Textarea "Lý do từ chối" (placeholder "Nhập góp ý để sinh viên chỉnh sửa và gửi lại", có error state).
- Footer: [Hủy] [Xác nhận từ chối (danger)].
- Validate: lý do rỗng → "Vui lòng nhập lý do từ chối."

**Hành động & toast:**

- Duyệt → "Đã duyệt hồ sơ Tiểu luận" / "Đã duyệt Đồ án và tạo phân công GVHD".
- Từ chối → "Đã từ chối hồ sơ Tiểu luận/Đồ án".
- Duyệt Đồ án: invalidate thêm `project/assignments` (tạo phân công GVHD).

**Trạng thái:** loading; error + Retry; empty theo filter.

---

### 3.3 LecturerSubmissionsPage — `/lecturer/submissions`

**Mục đích:** xem bài nộp theo mốc, tải file, nhận xét, nhập điểm (chung/riêng), chỉnh ngưỡng đạt Đồ án.

**PageHeader:**

- Title: "Bài nộp & Chấm điểm"
- Description: "Tải bài nộp, ghi nhận xét tiến độ và nhập điểm cho các hồ sơ đã duyệt"

**Card chọn hồ sơ:**

- Select "Chọn hồ sơ để xem bài nộp & chấm điểm" — options gộp ESSAY + PROJECT status=APPROVED:
  - `[Tiểu luận] {topic_title} — {group_name || submitter.full_name}`
  - `[Đồ án] {topic_title} — {student_code} {full_name}`

**Card "Danh sách bài nộp & Nhận xét":**
DataTable theo mốc nộp:

- **Mốc nộp**: `milestone_name` + phụ "Hạn: {deadline}"
- **File báo cáo**:
  - Có submission: `original_filename` + "Nộp lúc: {submitted_at}" + Badge danger "Nộp trễ" nếu `is_late`.
  - Chưa nộp: Badge danger "Quá hạn — Chưa nộp" hoặc warning "Chưa nộp".
- **Nhận xét**: text feedback hoặc "Chưa có nhận xét".
- **Actions** (phải, chỉ khi có submission): [Tải (secondary, Download)] [Nhận xét (primary, MessageSquare)]

**Card "Chấm điểm hồ sơ":**

- Header badges: `grading_mode` (info: "Chấm chung nhóm" / "Chấm riêng từng SV") + trạng thái công bố (success "Đã công bố (Khóa sửa)" / warning "Chưa công bố").
- **Khối ngưỡng đạt** (chỉ PROJECT): Input "Ngưỡng đạt Đồ án (0–10)" + Button secondary "Lưu ngưỡng đạt" (disabled nếu đã công bố).
- **Form chấm điểm:**
  - Nếu chấm chung (PROJECT, hoặc `grading_mode=SHARED`, hoặc nhóm 1 SV): Input "Điểm chung cho cả nhóm (0–10)" hoặc "Điểm sinh viên (0–10)" + Button "Lưu điểm".
  - Bảng điểm: Mã SV | Họ tên | Điểm | Kết luận (≥ {pass_threshold})
    - Cột Điểm: nếu chấm riêng & chưa công bố → Input số (0–10); nếu không → số hoặc "Chưa chấm".
    - Cột Kết luận: Badge neutral "Chưa chấm" / success "Đạt" / danger "Không đạt".
  - Nếu chấm riêng & chưa công bố: nút "Lưu điểm từng sinh viên" góc phải.

**Modal "Nhận xét bài nộp"** (size sm):

- Dòng "File: {original_filename}".
- Textarea "Nội dung nhận xét" (placeholder "Ghi nhận xét cho sinh viên...").
- Footer: [Hủy] [Lưu nhận xét] — validate không rỗng.

**Hành động & toast:**

- Tải file → lỗi: "Không thể tải file".
- Lưu nhận xét → "Đã lưu nhận xét bài nộp".
- Lưu điểm → "Lưu điểm thành công" (invalidate grading + pending).
- Lưu ngưỡng → "Đã cập nhật ngưỡng đạt Đồ án".

**Trạng thái:** loading; error + Retry; empty khi chưa có hồ sơ approved: "Chưa có hồ sơ đã duyệt nào" / "Các hồ sơ Tiểu luận và Đồ án sau khi bạn duyệt sẽ xuất hiện ở đây để nhận xét và chấm điểm."

---

### 3.4 LecturerMilestonesPage — `/lecturer/milestones`

**Mục đích:** quản lý mốc nộp báo cáo Đồ án cho từng SV hướng dẫn (CRUD mốc).

**PageHeader:**

- Title: "Mốc thời gian Đồ án"
- Description: "Thiết lập và theo dõi các mốc nộp báo cáo định kỳ cho sinh viên bạn hướng dẫn"
- Action: [Button "Thêm mốc nộp" (Plus)] — chỉ hiện khi có SV hướng dẫn.

**Card chọn SV:** Select "Chọn sinh viên / Đồ án đang hướng dẫn" — options `{student_code} — {student_name} ({topic_title ?? period_code})`.

**Card "Danh sách mốc nộp":**
DataTable:

- **Thứ tự**: `sequence_no`
- **Tên mốc**: `milestone_name` + Badge info "Mốc cuối" nếu `is_final`
- **Hạn nộp**: `deadline`
- **Trạng thái nộp**:
  - `has_submission` → success "Đã nộp đúng hạn" / danger "Đã nộp (Trễ)".
  - `is_overdue` → danger "Quá hạn".
  - còn lại → warning "Chưa nộp".
- **Actions** (phải): [Sửa (secondary, Pencil)] [Xóa (danger, Trash2, disabled nếu `has_submission`)].

Empty text: "Chưa có mốc nộp nào cho sinh viên này".

**Modal "Tạo mốc nộp mới" / "Cập nhật mốc nộp"** (size sm):

- Input "Tên mốc" (placeholder "Ví dụ: Nộp báo cáo giữa kỳ")
- Input "Thứ tự mốc" (number) — khi tạo mới tự điền = max(sequence_no) + 1
- Input "Hạn nộp" (datetime-local)
- Checkbox "Đánh dấu là mốc cuối kỳ (dùng để chấm điểm)"
- Footer: [Hủy] [Tạo mốc / Lưu thay đổi]
- Validate: thiếu tên/thứ tự/hạn → "Vui lòng nhập đầy đủ tên mốc, thứ tự và hạn nộp"

**ConfirmDialog "Xác nhận xóa mốc nộp":**

- Message: `Bạn chắc chắn muốn xóa mốc "{milestone_name}"?`
- Confirm danger: "Xóa mốc".

**Hành động & toast:**

- Tạo → "Tạo mốc nộp thành công".
- Sửa → "Cập nhật mốc nộp thành công".
- Xóa → "Đã xóa mốc nộp".

**Trạng thái:**

- loading assignments; error + Retry.
- Empty khi chưa hướng dẫn SV nào: "Bạn chưa hướng dẫn sinh viên Đồ án nào" / "Sau khi bạn duyệt đề xuất Đồ án của sinh viên, phân công GVHD sẽ xuất hiện tại đây."

---

## 4. Nhóm Quản lý (manager)

### 4.1 ManagerHomePage — `/manager/home`

**Mục đích:** dashboard tổng quan: số lớp Tiểu luận, đợt Đồ án, hồ sơ đủ điểm chờ công bố.

**Bố cục:** PageHeader + 3 stat cards (hàng ngang) + 1 Card danh sách.

**PageHeader:**

- Title: `Xin chào, {full_name || email}`
- Description: "Tổng quan đào tạo: các lớp Tiểu luận, đợt Đồ án tốt nghiệp và hồ sơ chờ công bố điểm"
- Action: [Button "Thống kê & Công bố điểm" (BarChart3)] → `/manager/statistics`

**3 stat cards:**
| Card | Icon | Số | Phụ đề | Tone |
|---|---|---|---|---|
| Lớp học phần Tiểu luận | BookOpen | `sections.length` | "Đang quản lý trong hệ thống" | primary |
| Đợt Đồ án tốt nghiệp | CalendarClock | `periods.length` | "Theo học kỳ & năm học" | info |
| Chờ duyệt công bố điểm | CheckCircle2 | `pending.length` | "Hồ sơ đã nhập đủ điểm thành viên" | warning |

**Card "Hồ sơ đủ điểm đang chờ công bố":**

- Action: Button ghost "Đi tới công bố & thống kê" (ArrowRight) → `/manager/statistics`
- Empty: "Không có hồ sơ nào chờ công bố" / "Tất cả bảng điểm đã chấm đủ đều đã được công bố cho sinh viên."
- DataTable:
  - **Loại**: Badge info "Tiểu luận" / neutral "Đồ án"
  - **Đề tài**: `topic_title`; phụ `{scope_code} • {group_name}` (bỏ • nếu không có nhóm)
  - **Số SV**: `student_count`
  - **Ngưỡng đạt**: `pass_threshold`

**Trạng thái:** loading; error + Retry (refetch 2 query).
**Điều hướng:** `/manager/statistics`.

---

### 4.2 ManagerStatisticsPage — `/manager/statistics`

**Mục đích:** thống kê kết quả SV theo lớp/đợt và duyệt công bố bảng điểm.

**Bố cục:** PageHeader + 2 Card xếp dọc + 1 Modal preview + 1 ConfirmDialog.

**PageHeader:**

- Title: "Thống kê & Công bố điểm"
- Description: "Theo dõi số sinh viên đạt theo lớp học phần hoặc đợt Đồ án, và duyệt công bố bảng điểm"

**Card 1 — "Thống kê kết quả sinh viên":**

- Hàng filter (2 Select cạnh nhau):
  - **Loại hình**: `Tiểu luận (theo lớp học phần)` / `Đồ án tốt nghiệp (theo đợt)` (mặc định ESSAY).
  - **Lớp học phần** hoặc **Đợt Đồ án** (label đổi theo Loại hình): options `{code} — {name}`; tự chọn phần tử đầu khi rỗng.
- Khi có `stats`:
  - **4 ô số liệu**: Tổng sinh viên (`total`), Đạt (`passed`, success), Không đạt (`failed`, danger), Chưa chấm (`ungraded`, warning).
  - **Thanh tỷ lệ đạt**: dòng "Tỷ lệ đạt — {scope_name}" + `{pass_rate}%` primary bên phải; progress bar nền border, fill success, width = pass_rate%.
- Empty (chưa có lớp/đợt): "Chưa có lớp hoặc đợt nào để thống kê" (icon BarChart3).

**Card 2 — "Hồ sơ đủ điểm chờ công bố":**

- Empty: "Không có hồ sơ nào đang chờ công bố" / "Khi giảng viên nhập đủ điểm cho mọi thành viên của một hồ sơ, hồ sơ đó sẽ hiện tại đây."
- DataTable:
  - **Loại**: Badge info "Tiểu luận" / neutral "Đồ án"
  - **Đề tài**: `topic_title`; phụ `{scope_code} • {group_name}`
  - **Số SV**
  - **Ngưỡng đạt**
  - **Actions** (phải): [Xem điểm (secondary, Eye)] [Công bố (primary, CheckCircle2)]

**Modal "Chi tiết bảng điểm hồ sơ"** (size md):

- Tên đề tài `topic_title`.
- DataTable: Mã SV | Họ tên | Điểm | Kết luận (≥ `pass_threshold`) — Badge success "Đạt" / danger "Không đạt".
- Footer: [Đóng].

**ConfirmDialog "Xác nhận công bố điểm":**

- Message: `Công bố điểm cho hồ sơ "{topic_title}" ({student_count} sinh viên)? Sau khi công bố, giảng viên sẽ không thể sửa điểm và sinh viên sẽ nhìn thấy kết quả ngay.`
- Confirm: "Công bố ngay".

**Hành động & toast:**

- Xem điểm → Modal preview (`getGrading(regId)`).
- Công bố → `publishResults(regId)` → "Đã công bố điểm thành công"; invalidate `results/pending` + `results/statistics`.
- Lỗi → toast error, đóng confirm.

**Trạng thái:** loading (scopes/stats/pending/preview); error + Retry từng khối; empty state từng Card.

---

## 5. Luồng điều hướng chính

### 5.1 Sinh viên (student)

```
/login
  → /student/home
      ├─ → /student/registrations  (gửi / sửa & gửi lại đề tài)
      ├─ → /student/group          (tạo nhóm, thêm thành viên)
      ├─ → /student/submissions    (upload / tải file / xem nhận xét)
      └─ → /student/result         (xem điểm đã công bố)
```

### 5.2 Giảng viên (lecturer)

```
/login
  → /lecturer/home
      ├─ → /lecturer/registrations (duyệt / từ chối đề tài)
      ├─ → /lecturer/submissions   (xem bài nộp, nhận xét, chấm điểm)
      └─ → /lecturer/milestones    (CRUD mốc nộp Đồ án)
```

### 5.3 Quản lý (manager)

```
/login
  → /manager/home
      └─ → /manager/statistics (thống kê + duyệt công bố điểm)
```

### 5.4 Vòng đời hồ sơ (end-to-end)

1. **SV** tạo nhóm (Tiểu luận) → gửi đề tài → trạng thái `PENDING`.
2. **GV** duyệt → `APPROVED` (Đồ án: tự tạo phân công GVHD) hoặc từ chối kèm lý do → `REJECTED`.
3. Nếu `REJECTED`, **SV** sửa & gửi lại → quay lại `PENDING`.
4. **GV** tạo mốc nộp (Đồ án) → **SV** upload file theo mốc.
5. **GV** nhận xét + nhập điểm → hồ sơ "đủ điểm" xuất hiện ở hàng chờ công bố.
6. **Manager** xem preview → công bố → **SV** thấy điểm ở `/student/result`.

---

## 6. Ghi chú khi dùng tài liệu này với AI

- Mỗi trang đều theo cấu trúc: **Mục đích → Bố cục → Thành phần → Hành động → Trạng thái**.
- Tên component (`PageHeader`, `Card`, `DataTable`, ...) và tone màu (`primary`, `success`, `warning`, `danger`, `info`, `neutral`) dùng nhất quán toàn hệ thống.
- Khi mô tả UI bằng lời cho AI: nêu rõ _màn hình nào_ (route), _thành phần nào_ (Card/Table/Modal), _nhãn tiếng Việt_ (giữ nguyên), _trạng thái_ (loading/empty/error), _hành động_ (bấm nút nào → hiệu ứng gì).
