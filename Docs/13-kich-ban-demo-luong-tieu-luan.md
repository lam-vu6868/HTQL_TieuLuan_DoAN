# Kịch bản Demo & Thuyết trình — Luồng Tiểu luận (Tuấn Anh)

> **Phân công trình bày:** Tuấn Anh demo luồng **Tiểu luận** — Lâm Vũ demo luồng **Đồ án tốt nghiệp** ([12-kich-ban-demo-luong-do-an.md](12-kich-ban-demo-luong-do-an.md)).  
> **Thời lượng dự kiến:** ~4 phút.  
> **Mật khẩu chung mọi tài khoản mẫu:** `Password@123`.

---

## 1. Chuẩn bị trước khi demo (1 phút)

1. Đảm bảo hệ thống đã chạy sạch với dữ liệu seed mới nhất (đã có `SV013`, `SV014`, `SV015` để test thêm thành viên vào nhóm):
   ```powershell
   cd d:\HTQL_TieuLuan_DoAN\WEB
   docker compose down -v
   docker compose up -d --build
   ```
2. Mở sẵn trình duyệt tại `http://localhost:5173`.
3. Chuẩn bị sẵn 1 file PDF nhỏ trên máy (vd: `bao_cao.pdf`) để upload ở Bước 3.

### Bảng tài khoản dùng trong kịch bản

| Vai trò | Email | Mục đích |
| --- | --- | --- |
| **Sinh viên** | `sv06@student.bdu.edu.vn` *(Bùi Quang Minh)* | Tạo nhóm mới ở `ITE401-01`, thêm `SV013` / `SV014`, gửi đề tài Tiểu luận |
| **Sinh viên** | `sv10@student.bdu.edu.vn` *(Phan Thị Mai)* | Trưởng `Nhóm 3` (`ITE401-03`) bị từ chối sẵn → thêm `SV015` & bấm **Sửa & gửi lại** |
| **Sinh viên** | `sv12@student.bdu.edu.vn` *(Vũ Thị Hương)* | Hồ sơ Tiểu luận cá nhân đã `APPROVED` (`ITE401-03`) → demo **Nộp bài** |
| **Sinh viên** | `sv02@student.bdu.edu.vn` *(Phạm Quốc Dũng)* | Thành viên thường `Nhóm 1` (`ITE401-01`) → demo **Xem kết quả** sau khi Admin công bố |
| **Sinh viên** | `sv05@student.bdu.edu.vn` *(Hoàng Thị Lan)* | *(Tùy chọn)* Lớp `ITE401-02` đã hết hạn đăng ký → minh họa khóa hết hạn |
| **Giảng viên** | `gv01@bdu.edu.vn` *(Nguyễn Văn An)* | Phụ trách `ITE401-01` (**Chấm chung `SHARED`**) — duyệt/từ chối & chấm điểm nhóm |
| **Giảng viên** | `gv03@bdu.edu.vn` *(Lê Hoàng Cường)* | Phụ trách `ITE401-03` (**Chấm riêng `INDIVIDUAL`**) — minh họa chấm từng SV |
| **Quản lý** | `admin@bdu.edu.vn` *(Quản lý đào tạo)* | Công bố điểm nhóm Tiểu luận & xem thống kê SV đạt theo lớp |

---

## 2. Mở đầu ngắn gọn (30 giây) — Đặc thù luồng Tiểu luận

Giới thiệu nhanh 3 đặc điểm chính của **Tiểu luận**:
1. Gắn với **Lớp học phần** (`course_sections`), có **1 Giảng viên phụ trách cố định** và danh sách sinh viên thuộc lớp (`section_students`).
2. Cho phép làm **cá nhân hoặc theo nhóm** (`essay_groups`, `group_members`) — chỉ nhóm trưởng được thêm thành viên cùng lớp bằng mã SV, gửi hồ sơ và nộp bài; danh sách thành viên tự khóa sau khi gửi hồ sơ.
3. Có **1 hạn nộp báo cáo duy nhất** ở cấp lớp và hỗ trợ **2 chế độ chấm điểm**:
   - **Chấm chung (`SHARED`)**: nhập 1 điểm, cả nhóm cùng nhận điểm đó (`ITE401-01`).
   - **Chấm riêng (`INDIVIDUAL`)**: nhập điểm riêng cho từng sinh viên trong nhóm (`ITE401-03`).

---

## 3. Kịch bản demo trực tiếp (5 bước — ~3.5 phút)

### Bước 1: Sinh viên tạo nhóm, thêm thành viên & đăng ký đề tài Tiểu luận
- **Đăng nhập `sv06@student.bdu.edu.vn`** *(lớp `ITE401-01`, đang mở ĐK)*:
  - Vào **Nhóm của tôi** → bấm **Tạo nhóm mới** (vd: `Nhóm 4`) → hệ thống gán `SV006` làm **Nhóm trưởng**.
  - Ở ô **Thêm thành viên cùng lớp**, nhập mã **`SV013`** → bấm **Thêm thành viên** → thành công (thấy ngay `SV013 — Ngô Minh Tuấn` vào nhóm; có thể nhập thêm **`SV014`** cho đủ 3/3).
  - Vào **Đăng ký đề tài → tab Tiểu luận** → bấm **Đăng ký Tiểu luận** → chọn `ITE401-01`, nhập tên đề tài & mô tả → **Gửi hồ sơ** → trạng thái **`Chờ duyệt`**.
  - *Nhấn mạnh:* trên bảng **Danh sách hồ sơ Tiểu luận trong lớp** hiển thị rõ tên **Nhóm** và **Trưởng nhóm**; lúc này quay lại **Nhóm của tôi** sẽ thấy danh sách thành viên đã bị khóa không cho sửa nữa.
- *(Tùy chọn — ca bị từ chối)* **Đăng nhập `sv10@student.bdu.edu.vn`** *(trưởng `Nhóm 3`, lớp `ITE401-03`)*:
  - Vào **Đăng ký đề tài → tab Tiểu luận** thấy sẵn hồ sơ **`Bị từ chối`** kèm lý do của `GV003` → bấm **Sửa & gửi lại** → quay về **`Chờ duyệt`**.
- *(Tùy chọn — ca hết hạn đăng ký)* **Đăng nhập `sv05@student.bdu.edu.vn`**:
  - Vào **Đăng ký đề tài** thấy lớp `ITE401-02` hiện badge đỏ **`Hết hạn ĐK`**, nếu cố gửi hồ sơ sẽ bị chặn (`REGISTRATION_CLOSED`).

### Bước 2: Giảng viên duyệt / từ chối đề tài Tiểu luận
- **Đăng nhập `gv01@bdu.edu.vn`** *(phụ trách `ITE401-01`)*:
  - Trang chủ hiển thị ngay số **Hồ sơ chờ duyệt** (`SV004` có sẵn và `Nhóm 4` của `SV006` vừa gửi).
  - Vào **Duyệt đề tài → tab Tiểu luận**:
    - Bấm **Từ chối** 1 hồ sơ (nhập lý do từ chối bắt buộc) để minh họa luồng trả về cho SV sửa.
    - Bấm **Duyệt** 1 hồ sơ → chuyển sang **`Đã duyệt`**.

### Bước 3: Sinh viên nộp báo cáo Tiểu luận (1 hạn nộp duy nhất)
- **Đăng nhập `sv12@student.bdu.edu.vn`** *(lớp `ITE401-03`, hồ sơ cá nhân đã `APPROVED`, chưa nộp bài)*:
  - Vào **Nộp bài** → chọn hồ sơ Tiểu luận → thấy đúng **1 ô "Bài nộp tiểu luận"** (không có chuỗi mốc trung gian như Đồ án).
  - Upload file `bao_cao.pdf` → xác nhận `ConfirmDialog` → hiện nhãn xanh **`Đã nộp đúng hạn`**.

### Bước 4: Giảng viên nhận xét & chấm điểm (cả 2 chế độ: Chấm chung & Chấm riêng)
- **Chế độ Chấm chung (`SHARED`) — Đăng nhập `gv01@bdu.edu.vn`**:
  - Vào **Bài nộp & điểm** → chọn **`Nhóm 1`** (`ITE401-01`).
  - Bấm **Nhận xét** cập nhật góp ý cho bài nộp `tieu_luan_nhom1.pdf`.
  - Nhập 1 ô **Điểm chung cho cả nhóm** (vd: `9.0`) → bấm **Lưu điểm** → cả 3 thành viên (`SV001`, `SV002`, `SV003`) tự động nhận cùng điểm `9.0`.
- **Chế độ Chấm riêng (`INDIVIDUAL`) — Đăng nhập `gv03@bdu.edu.vn`**:
  - Vào **Bài nộp & điểm** → chọn **`Nhóm 2`** (`ITE401-03`) → cho thầy thấy 3 thành viên trong cùng 1 nhóm có 3 điểm khác nhau (`SV007: 8.0 Đạt`, `SV008: 3.5 Không đạt`, `SV009: 6.5 Đạt`, ngưỡng `4.00`).
  - Chuyển sang **`SV012`** (vừa nộp bài ở Bước 3) → bấm **Tải** file, ghi **Nhận xét** và nhập điểm.

### Bước 5: Quản lý thống kê theo lớp & công bố điểm cả nhóm → Thành viên xem điểm
- **Đăng nhập `admin@bdu.edu.vn`**:
  - Vào **Thống kê** → chọn **Tiểu luận → `ITE401-03`** → chỉ cho thầy thấy bảng thống kê đếm theo **từng sinh viên** (không đếm theo nhóm): đủ cả **Đạt / Không đạt / Chưa chấm / Tỷ lệ đạt**.
  - Kéo xuống bảng **Hồ sơ đủ điểm chờ công bố** → bấm **Xem điểm** kiểm tra `Nhóm 1` → bấm **Công bố** *(công bố cả 3 thành viên trong cùng 1 giao dịch)*.
- **Đăng nhập `sv02@student.bdu.edu.vn`** *(thành viên thường của Nhóm 1, không phải trưởng nhóm)*:
  - Vào **Kết quả** → thấy ngay điểm **`9.0` — Ngưỡng `4.00` — Kết luận: `Đạt`** *(chứng minh thành viên thường chỉ xem được điểm của chính mình sau khi Quản lý công bố)*.

---

## 4. Các câu hỏi thầy hay hỏi sâu về luồng Tiểu luận (gợi ý trả lời)

1. **Làm sao chặn sinh viên khác lớp tham gia vào nhóm, hoặc 1 sinh viên ở 2 nhóm trong cùng 1 lớp?**
   - Chặn trực tiếp ở mức **PostgreSQL** bằng **khóa ngoại ghép** `(section_id, student_id)` tới `section_students`, `(group_id, section_id)` tới `essay_groups`, và `UNIQUE(section_id, student_id)` trên bảng `group_members`, kết hợp Partial Unique Index đảm bảo mỗi nhóm tối đa 1 trưởng nhóm (`is_leader = true`).
2. **Tại sao bảng `results` lưu mỗi sinh viên 1 dòng thay vì lưu điểm thẳng vào `topic_registrations`?**
   - Vì Tiểu luận hỗ trợ cả **chấm chung (`SHARED`)** lẫn **chấm riêng (`INDIVIDUAL`)** theo nhóm. Lưu mỗi SV 1 dòng `(registration_id, student_id)` giúp xử lý trọn vẹn cả 2 chế độ mà không phải tạo thêm cột theo số lượng thành viên, đồng thời thống kê số SV đạt cực kỳ chính xác.
3. **Nộp bài Tiểu luận khác gì Đồ án ở mức CSDL?**
   - Dùng chung bảng `submissions`: Tiểu luận để `milestone_id = NULL` (ràng buộc Partial Unique Index đảm bảo mỗi hồ sơ 1 bài nộp hiện hành, so hạn với `course_sections.submission_deadline`); Đồ án gắn `milestone_id` (so hạn với `milestones.deadline`).
