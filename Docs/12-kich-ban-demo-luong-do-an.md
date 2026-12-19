# Kịch bản Demo & Thuyết trình — Luồng Đồ án tốt nghiệp (Lâm Vũ)

> **Phân công trình bày:** Tuấn Anh demo luồng **Tiểu luận** — Lâm Vũ demo luồng **Đồ án tốt nghiệp** (M4, M5 Mốc, M6 Điểm/Công bố/Thống kê).  
> **Thời lượng dự kiến:** ~4 phút.  
> **Mật khẩu chung mọi tài khoản mẫu:** `Password@123`.

---

## 1. Chuẩn bị trước khi demo (1 phút)

1. Reset dữ liệu sạch để khớp đúng kịch bản:
   ```powershell
   cd d:\HTQL_TieuLuan_DoAN\WEB
   docker compose down -v
   docker compose up -d --build
   ```
2. Mở sẵn trình duyệt tại `http://localhost:5173` (và tab phụ `http://localhost:8000/docs` nếu thầy muốn xem API Swagger).
3. Chuẩn bị sẵn 1 file PDF nhỏ trên máy (vd: `bao_cao.pdf`) để upload ở Bước 3.

### Bảng tài khoản dùng trong kịch bản

| Vai trò | Email | Mục đích |
| --- | --- | --- |
| **Sinh viên** | `sv03@student.bdu.edu.vn` *(Võ Thị Em)* | Luồng chính xuyên suốt: đăng ký → nộp bài → xem điểm |
| **Sinh viên** | `sv08@student.bdu.edu.vn` *(Trần Ngọc Anh)* | *(Tùy chọn)* Hồ sơ bị từ chối sẵn → demo sửa & đổi GV gửi lại |
| **Giảng viên** | `gv02@bdu.edu.vn` *(Trần Thị Bình)* | Duyệt Đồ án, đặt mốc thời gian, tải bài, nhận xét, chấm điểm |
| **Quản lý** | `admin@bdu.edu.vn` *(Quản lý đào tạo)* | Xem thống kê SV đạt & duyệt công bố điểm |

---

## 2. Mở đầu ngắn gọn (30 giây) — Khác biệt với luồng Tiểu luận

Giới thiệu nhanh 3 điểm khác biệt chính của **Đồ án tốt nghiệp**:
1. Thực hiện **cá nhân theo đợt** (`project_periods`), không theo lớp học phần hay nhóm.
2. Sinh viên **tự chọn Giảng viên hướng dẫn (GVHD)**; khi GV duyệt thì hệ thống **tự động tạo phân công GVHD** (`supervisor_assignments`) trong cùng giao dịch.
3. Có **nhiều mốc nộp tiến độ** (`milestones`) do GVHD tự thiết lập (bắt buộc tối đa 1 mốc cuối kỳ), thay vì 1 hạn nộp cố định như Tiểu luận.

---

## 3. Kịch bản demo trực tiếp (5 bước — ~3.5 phút)

### Bước 1: Sinh viên đăng ký đề tài Đồ án
- Đăng nhập **`sv03@student.bdu.edu.vn`**:
  - Cho thầy thấy Sidebar hiển thị tên thật (`Võ Thị Em`) và Trang chủ Dashboard.
  - Vào **Đăng ký đề tài → tab Đồ án tốt nghiệp** → bấm **Đăng ký Đồ án**.
  - Chọn đợt **`DA-2026-1`**, chọn GV **`GV002 — Trần Thị Bình`**, nhập tên đề tài & mô tả → bấm **Gửi hồ sơ**.
  - Kết quả: hồ sơ xuất hiện với trạng thái **`Chờ duyệt`**.
- *(Tùy chọn nếu còn thời gian — ca bị từ chối)*: Đăng nhập **`sv08@student.bdu.edu.vn`** → tab Đồ án thấy sẵn hồ sơ **`Bị từ chối`** kèm lý do của `GV002` → bấm **Sửa & gửi lại** và đổi sang `GV003`.

### Bước 2: GVHD duyệt đề tài & thiết lập mốc thời gian
- Đăng nhập **`gv02@bdu.edu.vn`**:
  - Trang chủ hiển thị ngay số **Hồ sơ chờ duyệt** (`SV003` vừa gửi) và danh sách SV Đồ án đang hướng dẫn (`SV005`).
  - Vào **Duyệt đề tài → tab Đồ án** → bấm **Duyệt** hồ sơ `SV003`.
  - *Nhấn mạnh với thầy:* hệ thống tự động tạo phân công GVHD (`supervisor_assignments`) gắn vào hồ sơ trong 1 transaction.
  - Vào **Mốc thời gian**:
    - Chọn `SV005` để cho thầy thấy 3 mốc mẫu có sẵn (Mốc 1 hiện rõ nhãn đỏ **`Đã nộp (Trễ)`**).
    - Chuyển sang **`SV003`** vừa duyệt → bấm **Thêm mốc nộp**, tạo 2 mốc:
      1. `Nộp đề cương` — thứ tự `1`, chọn hạn **hôm qua** *(để demo nộp trễ)*.
      2. `Báo cáo cuối kỳ` — thứ tự `2`, chọn hạn **tuần sau**, tích chọn **Mốc cuối kỳ**.

### Bước 3: Sinh viên nộp báo cáo (nộp trễ & đúng hạn)
- Đăng nhập lại **`sv03@student.bdu.edu.vn`**:
  - Vào **Nộp bài** → chọn hồ sơ Đồ án vừa được duyệt → thấy đúng 2 mốc `GV002` vừa tạo (Mốc 1 báo **`Quá hạn`**).
  - Upload `bao_cao.pdf` vào **Mốc 1** → xác nhận `ConfirmDialog` → hệ thống vẫn nhận và gắn nhãn đỏ **`Đã nộp (Trễ hạn)`**.
  - Upload `bao_cao.pdf` vào **Mốc 2** → gắn nhãn xanh **`Đã nộp đúng hạn`**.

### Bước 4: GVHD tải bài, nhận xét, chỉnh ngưỡng đạt & chấm điểm
- Đăng nhập **`gv02@bdu.edu.vn`**:
  - Vào **Bài nộp & điểm** → chọn hồ sơ **`SV003`**:
    - Bấm **Tải** để tải file `bao_cao.pdf` sinh viên vừa nộp.
    - Bấm **Nhận xét** → nhập nhận xét → bấm **Lưu nhận xét**.
    - Chỉnh **Ngưỡng đạt Đồ án** (mặc định `4.0`, thử đổi thành `5.0`) → bấm **Lưu ngưỡng đạt**.
    - Nhập điểm **`8.5`** → bấm **Lưu điểm** *(trạng thái: `Chưa công bố`)*.
  - *Nhấn mạnh với thầy:* sau khi đã có điểm, hệ thống tự khóa không cho sinh viên nộp/thay file nữa (`RESULT_LOCKED`).

### Bước 5: Quản lý xem thống kê & công bố điểm → Sinh viên xem kết quả
- Đăng nhập **`admin@bdu.edu.vn`**:
  - Vào **Thống kê** → chọn **Đồ án tốt nghiệp → `DA-2026-1`** để cho thầy thấy số SV **Tổng / Đạt / Không đạt / Chưa chấm / Tỷ lệ đạt**.
  - Kéo xuống bảng **Hồ sơ đủ điểm chờ công bố** → bấm **Xem điểm** kiểm tra → bấm **Công bố** cho `SV003`.
- Đăng nhập lại **`sv03@student.bdu.edu.vn`**:
  - Vào **Kết quả** → thấy ngay điểm **`8.5` — Ngưỡng `5.00` — Kết luận: `Đạt`**.
  - *Nhấn mạnh với thầy:* sinh viên chỉ thấy điểm của chính mình **sau khi Quản lý công bố**, và sau khi công bố giảng viên cũng bị khóa không sửa được điểm hay ngưỡng đạt nữa.

---

## 4. Các câu hỏi thầy hay hỏi sâu (gợi ý trả lời ngắn gọn)

1. **Vì sao tách `project_periods` và `course_sections` thay vì gộp chung 1 bảng?**
   - Hai thực thể khác hẳn bản chất và quan hệ: Lớp học phần gắn với môn học, 1 GV cố định, danh sách SV lớp, nhóm và 1 hạn nộp; Đợt Đồ án không gắn môn/nhóm, SV tự chọn GV, có `supervisor_assignments` và nhiều `milestones`. Gộp chung sẽ đầy cột `NULL` và mất toàn vẹn khóa ngoại.
2. **Hệ thống đảm bảo toàn vẹn dữ liệu & chống lỗi nghiệp vụ bằng cách nào?**
   - Kết hợp 2 lớp bảo vệ:
     - **Ở PostgreSQL**: `UNIQUE(period_id, student_id)` đảm bảo 1 SV tối đa 1 GVHD/đợt; Partial Unique Index đảm bảo mỗi phân công tối đa 1 mốc cuối (`is_final = true`); `CHECK (0 <= score <= 10)`.
     - **Ở Backend Service**: khóa bản ghi `SELECT ... FOR UPDATE` chống ghi đè đồng thời; chặn xóa mốc đã có bài nộp; chặn SV nộp file khi đã chấm điểm; chặn GV sửa điểm/ngưỡng đạt sau khi Quản lý đã công bố.
3. **Luồng Đồ án có bị lặp code với luồng Tiểu luận không?**
   - Không. Hai luồng dùng chung 3 bảng cốt lõi (`topic_registrations`, `submissions`, `results`) và dùng chung `RegistrationService` cho quy trình duyệt/từ chối/gửi lại, chỉ tách riêng phần đặc thù (nhóm/lớp ở Tiểu luận; phân công GVHD/mốc nộp ở Đồ án).
4. **Kiểm thử hệ thống thế nào?**
   - Đã có bộ test tự động **89 ca test (0 FAIL)** phủ trọn M1 → M6 + Full End-to-End tại `WEB/BE/tests/run_tests.bat`.
