# Kế hoạch chi tiết luồng M6, M5 (Mốc Đồ án) & M4 — Phần Lâm Vũ (`WEB/`)

Tài liệu này chốt rõ luồng nghiệp vụ, các quy tắc bắt buộc phải kiểm tra, danh sách API và danh sách file cần tạo trong `WEB/BE` & `WEB/FE` (bám sát [01-phan-tich-nghiep-vu.md](01-phan-tich-nghiep-vu.md) và [07-chi-tiet-ke-hoach-moi.md](07-chi-tiet-ke-hoach-moi.md)).

> **Nguyên tắc chung:**
> - **Không sửa model, không tạo migration mới** (15 bảng trong `WEB/BE/app/models/` đã đủ).
> - Giữ đúng kiến trúc phân lớp của `WEB/BE`: `Router → Schema → Service (kế thừa BaseService) → Repository → Model`.
> - Trả về format chuẩn `AppResponse` và ném lỗi qua `AppException` + `ErrorCode`.
> - Mỗi cụm làm xong đều có script test tự động trong `WEB/BE/tests/`.

---

## 1. Các điểm cần lưu ý / thiếu sót cần xử lý

1. **Bổ sung quyền xem danh sách lớp/đợt cho `MANAGER` (Quản lý)**:
   - Hiện `GET /essay/sections` chỉ cho `STUDENT` và `LECTURER`.
   - Quản lý cần API lấy danh sách lớp học phần và đợt Đồ án để lọc trên màn hình thống kê và công bố điểm.
2. **Bổ sung phần còn trống của M4 trong `RegistrationService`**:
   - Trong `WEB/BE/app/services/registration.py`, nhánh `PROJECT` của `_ensure_can_review` hiện đang trả `NotImplementedYetError`.
   - Khi GV **duyệt (`approve`) hồ sơ Đồ án**, phải **tạo tự động `SupervisorAssignment`** `(period_id, student_id, lecturer_id)` và gắn vào `reg.assignment_id` trong cùng một giao dịch.
   - Cần API lấy danh sách **đợt Đồ án** (`GET /project/periods`) và **danh sách giảng viên** (`GET /project/lecturers`) để sinh viên chọn khi đăng ký.
3. **4 quy tắc bắt buộc phải chặn ở M6 (Nhận xét & Chấm điểm)**:
   - Tiểu luận `SHARED` → nhập 1 điểm, hệ thống ghi cùng điểm cho **tất cả thành viên nhóm**; `INDIVIDUAL` → nhập điểm riêng từng sinh viên.
   - Chỉ cho Quản lý công bố khi **mọi thành viên** của hồ sơ đã có điểm.
   - Khi điểm đã **công bố (`PUBLISHED`)**, khóa không cho sửa điểm và không cho đổi ngưỡng đạt (`pass_threshold`).
   - Sinh viên xem điểm của mình **chỉ thấy các dòng đã `PUBLISHED`**.
4. **Quy tắc bắt buộc ở M5 (Mốc nộp Đồ án)**:
   - Chỉ GVHD của phân công (`supervisor_assignments.lecturer_id`) được tạo/sửa/xóa mốc.
   - Mỗi phân công chỉ có **tối đa 1 mốc cuối (`is_final = True`)** (khớp partial unique index `uq_milestone_one_final`).
   - Có API xem danh sách bài nộp của hồ sơ để GV xem bài nộp mẫu (đã seed sẵn trong DB) và chấm điểm/nhận xét ngay, không bị chặn bởi phần upload file của Tuấn Anh.

---

## 2. Danh sách API dự kiến theo 3 cụm

### Cụm 1: M6 — Nhận xét, chấm điểm, công bố & thống kê (`prefix="/results"`)

| Method & Endpoint | Vai trò | Chức năng |
| --- | --- | --- |
| `GET /results/submissions` | `LECTURER`, `STUDENT` | Xem danh sách bài nộp (lọc theo `registration_id`) để GV xem bài & nhận xét/chấm điểm |
| `PUT /results/submissions/{submission_id}/feedback` | `LECTURER` | GV phụ trách lớp (Tiểu luận) hoặc GVHD (Đồ án) ghi/sửa nhận xét bài nộp |
| `GET /results/registrations/{registration_id}` | `LECTURER`, `MANAGER` | Xem bảng điểm hiện tại của các sinh viên trong 1 hồ sơ đã duyệt (kèm `grading_mode`, `pass_threshold`) |
| `PUT /results/registrations/{registration_id}/scores` | `LECTURER` | Nhập/cập nhật điểm (tự xử lý `SHARED` cả nhóm hoặc `INDIVIDUAL` từng SV; chặn nếu đã `PUBLISHED`) |
| `PATCH /results/registrations/{registration_id}/threshold` | `LECTURER` | GVHD chỉnh `pass_threshold` cho hồ sơ Đồ án trước khi công bố |
| `GET /results/pending-publication` | `MANAGER` | Danh sách hồ sơ đã đủ điểm cho mọi thành viên nhưng chưa công bố hết |
| `POST /results/registrations/{registration_id}/publish` | `MANAGER` | Công bố toàn bộ điểm của hồ sơ (`UNPUBLISHED → PUBLISHED`) trong 1 giao dịch |
| `GET /results/me` | `STUDENT` | Sinh viên xem các dòng điểm **đã công bố** của chính mình |
| `GET /results/scopes` | `MANAGER`, `LECTURER` | Danh sách lớp học phần & đợt Đồ án để lọc màn hình thống kê |
| `GET /results/statistics` | `MANAGER`, `LECTURER` | Thống kê số SV `passed` (đạt), `failed` (không đạt), `ungraded` (chưa chấm) theo `registration_type` + `scope_id` |

### Cụm 2: M5 (phần của bạn) — Mốc nộp Đồ án (`prefix="/milestones"`)

| Method & Endpoint | Vai trò | Chức năng |
| --- | --- | --- |
| `GET /milestones` | `LECTURER`, `STUDENT` | Xem danh sách mốc nộp theo `assignment_id` (hoặc mốc của các đồ án mình liên quan) |
| `POST /milestones` | `LECTURER` | GVHD tạo mốc nộp mới cho phân công (`milestone_name`, `sequence_no`, `deadline`, `is_final`) |
| `PUT /milestones/{milestone_id}` | `LECTURER` | GVHD cập nhật tên mốc, thứ tự, hạn nộp hoặc cờ `is_final` |
| `DELETE /milestones/{milestone_id}` | `LECTURER` | GVHD xóa mốc (chặn nếu mốc đã có bài nộp) |

### Cụm 3: M4 — Đăng ký Đồ án tốt nghiệp (`prefix="/project"`)

| Method & Endpoint | Vai trò | Chức năng |
| --- | --- | --- |
| `GET /project/periods` | `STUDENT`, `LECTURER`, `MANAGER` | Danh sách đợt Đồ án (kèm cờ `is_registration_open`) |
| `GET /project/lecturers` | `STUDENT` | Danh sách giảng viên để sinh viên chọn `proposed_lecturer_id` |
| `POST /project/registrations` | `STUDENT` | Sinh viên gửi đề xuất đề tài Đồ án cho giảng viên đã chọn |
| `PUT /project/registrations/{registration_id}` | `STUDENT` | Sửa và gửi lại hồ sơ Đồ án bị từ chối (tái sử dụng `RegistrationService.resubmit`, cho phép đổi GV nếu cần) |
| `GET /project/registrations` | `STUDENT`, `LECTURER` | Xem danh sách hồ sơ Đồ án (SV thấy của mình; GV thấy hồ sơ gửi tới mình) |
| `POST /project/registrations/{registration_id}/review` | `LECTURER` | GV duyệt/từ chối hồ sơ Đồ án (khi duyệt tự tạo `SupervisorAssignment` + gắn `assignment_id`) |
| `GET /project/assignments` | `STUDENT`, `LECTURER` | Xem danh sách phân công GVHD (dùng để nối sang trang đặt mốc M5) |

---

## 3. Cấu trúc file cần tạo & cập nhật

### Phía `WEB/BE` *(không cần tạo thêm thư mục mới)*

| Cụm | File tạo mới | File có sẵn cần cập nhật |
| --- | --- | --- |
| **Cụm 1 — M6** | `app/repositories/result.py`<br>`app/schemas/result.py`<br>`app/services/result.py`<br>`app/routers/result.py`<br>`tests/test_result_flow.py` | `app/core/error_code.py`<br>`main.py` |
| **Cụm 2 — M5 (Mốc)** | `app/repositories/milestone.py`<br>`app/schemas/milestone.py`<br>`app/services/milestone.py`<br>`app/routers/milestone.py`<br>`tests/test_milestone_flow.py` | `app/core/error_code.py`<br>`main.py` |
| **Cụm 3 — M4 (Đồ án)** | `app/repositories/project.py`<br>`app/schemas/project.py`<br>`app/services/project.py`<br>`app/routers/project.py`<br>`tests/test_project_flow.py` | `app/services/registration.py`<br>`app/core/error_code.py`<br>`main.py` |

### Phía `WEB/FE` *(không cần tạo thêm thư mục mới)*

- `src/services/`: `resultService.js`, `milestoneService.js`, `projectService.js`
- `src/pages/lecturer/`: trang nhận xét & chấm điểm, trang quản lý mốc Đồ án, trang duyệt Đồ án
- `src/pages/manager/`: trang công bố điểm & thống kê SV đạt
- `src/pages/student/`: trang xem điểm đã công bố, trang xem mốc nộp, trang đăng ký Đồ án
- Cập nhật `src/constants/routes.js` và `src/routes/AppRouter.jsx`

---

## 4. Checklist thực hiện

### Hôm nay — Thứ 3 (1/12)
- [x] Setup DB, chạy migration, chạy seed, bật HTTPS (`mkcert`)
- [x] Viết & chạy test tự động M3 BE (`tests/test_essay_flow.py` — 15/15 PASS)
- [x] Code **Cụm 1 (M6 BE)** + test tự động `tests/test_result_flow.py` (19/19 PASS)
- [x] Code **Cụm 2 (M5 Mốc BE)** + test tự động `tests/test_milestone_flow.py` (11/11 PASS)
- [ ] Làm FE tối giản cho M6 (GV chấm điểm/nhận xét, Quản lý công bố & thống kê, SV xem điểm)

### Ngày mai — Thứ 4 (2/12)
- [x] Code **Cụm 3 (M4 BE)** + test tự động `tests/test_project_flow.py` (12/12 PASS)
- [ ] Làm FE cho M4 (SV đăng ký Đồ án, GV duyệt Đồ án & đặt mốc)
- [ ] Ghép nhánh với Tuấn Anh, reset DB, chạy trọn 6 bước demo sáng T5
