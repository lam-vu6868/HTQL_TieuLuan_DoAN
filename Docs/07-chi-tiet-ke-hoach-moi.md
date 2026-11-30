# Kế hoạch triển khai & phân công (đã style lại)

> **Quy ước:** "Bạn" = Tuấn Anh. "Đồng đội" = Lâm Vũ.

---

## 1. Bảng phân công module

| Module                     | Người làm                    | Ghi chú                                                                                            |
| -------------------------- | ---------------------------- | -------------------------------------------------------------------------------------------------- |
| **M0, M1**                 | Bạn (đã xong)                |                                                                                                    |
| **M2**                     | Bạn — bản rút gọn            | Chỉ seed dữ liệu: lớp, ghi danh, phân công GV, đợt Đồ án, vài bài nộp mẫu. **Bỏ giao diện admin.** |
| **M3 — Đăng ký Tiểu luận** | Bạn                          | Thiết kế `RegistrationService` dùng chung để M4 tái sử dụng                                        |
| **M4 — Đăng ký Đồ án**     | Đồng đội                     | Đợt mở, chọn GV, duyệt, phân công GVHD                                                             |
| **M5 — Nộp bài & mốc**     | Chia đôi                     | **Bạn:** nộp/thay file, cờ nộp trễ, tải file. **Đồng đội:** đặt mốc Đồ án                          |
| **M6 — Nhận xét & điểm**   | Đồng đội                     | Nhận xét, chấm điểm, công bố, thống kê, ngưỡng đạt                                                 |
| **M7**                     | **Cắt**                      | Không nằm trong 5 chức năng bắt buộc                                                               |
| **M8**                     | Đồng đội (nếu còn thời gian) | Chỉ README và chạy local, bỏ Docker nếu thiếu giờ                                                  |

> FE đi cùng phần BE của ai thì người đó làm — có thể nhờ DeepSeek hỗ trợ.

---

## 2. Cắt phạm vi cho demo sáng T5

5 chức năng bắt buộc **không cần**: quản lý tài khoản qua giao diện, quên mật khẩu, Docker.

**Đề xuất cắt:**

- **Admin UI của M2** → dùng seed (thêm vài lớp, ghi danh, phân công GV, một đợt Đồ án để đồng đội test mà không đụng DB).
- **M7** (quên mật khẩu).
- **M8** → chỉ giữ mức chạy được ở local.
- **Chuyển trưởng nhóm** → làm sau cùng.

---

## 3. Phần của Bạn (hôm nay + nửa ngày mai) — theo thứ tự ưu tiên

1. **Hôm nay:** seed bổ sung → **M3 BE**: thiết kế `RegistrationService` dùng chung (vì M4 của đồng đội sẽ dùng lại) + endpoint đăng ký tiểu luận mức tối giản. Test qua Swagger.
2. **Sáng mai:** **M5 BE** — nộp bài (upload file, cờ nộp trễ, tải file). Đây là phần **khó nhất và chỉ có một chỗ**, làm trước khi bàn giao. Nếu còn thời gian thì thêm FE trang đăng ký/nộp bài ở mức xấu nhưng chạy được.
3. **Để đồng đội làm:** nhận xét, chấm điểm, thống kê, công bố — phần truy vấn lặp theo mẫu, AI làm tốt khi đã có mẫu.

> Việc nộp bài và chấm điểm dùng chung cho cả Tiểu luận lẫn Đồ án → phần bạn xong sẽ thành nền cho đồng đội.

---

## 5. Checklist

### 5.1. Chốt trước khi làm (Bạn, hôm nay, 10 phút)

- [x] **Mốc/hạn nộp của Tiểu luận:** dùng chung bảng mốc với Đồ án hay lấy từ cấu hình lớp? (Hai chức năng bắt buộc "nộp định kỳ" và "quản lý thời gian theo kế hoạch" phụ thuộc chỗ này; hiện chưa ai nhận phần mốc của Tiểu luận.)
- [x] **Nơi lưu file nộp** (thư mục local), **dung lượng tối đa**, **định dạng cho phép**.

### 5.2. Bạn — Hôm nay (làm theo thứ tự, hết giờ thì dừng)

- [x] **M2 rút gọn:** bổ sung seed (≥ 2 lớp, ~8 SV để tạo nhóm và có số liệu đạt/không đạt, GV có chỉ tiêu, 1 đợt Đồ án, vài bài nộp mẫu), chạy lại seed không lỗi, mật khẩu test thống nhất.
- [ ] **M3 BE:** `RegistrationService` dùng chung, tạo nhóm, hồ sơ đề tài, GV duyệt/từ chối — test qua Swagger.
- [ ] **M5 BE:** nộp/thay file, cờ nộp trễ, tải file.
- [ ] **FE tối giản** (nhờ DeepSeek): trang đăng ký đề tài, GV duyệt, nộp bài.
- [ ] **Bàn giao:** viết `HANDOFF.md`, chỉ rõ 1 endpoint mẫu làm trọn từ model → FE, xuất `/openapi.json`, push `dev`, khóa model & migration, nhắn đồng đội.

### 5.3. Đồng đội — T3 (1/12)

- [ ] Pull `dev`, chạy BE/FE theo `HANDOFF.md`, chạy seed, đăng nhập thử 3 vai trò.
- [ ] **M6 BE:** nhận xét, chấm điểm (chung/riêng), công bố, ngưỡng đạt, thống kê SV đạt.
- [ ] Mốc / kế hoạch thời gian (theo quyết định ở mục "Chốt trước").
- [ ] **FE:** trang GV chấm điểm/nhận xét, trang thống kê cho quản lý.

### 5.4. Đồng đội — T4 (2/12) ban ngày

- [ ] **M4 BE:** đợt mở, SV chọn GV, GV duyệt, tạo phân công GVHD (dùng lại `RegistrationService`).
- [ ] **FE:** trang đăng ký Đồ án.
- [ ] Phần M5/M6 chưa kịp làm hôm nay (nếu còn).

### 5.5. Cả hai — T4 tối (chỉ ghép và sửa lỗi, không thêm tính năng)

- [ ] Reset DB, seed lại, chạy trọn kịch bản demo bên dưới.
- [ ] Sửa lỗi chặn demo, bỏ qua lỗi nhỏ.
- [ ] README ngắn cách chạy local.
- [ ] Style FE bằng DeepSeek (chỉ làm nếu còn giờ).
- [ ] Chụp màn hình hoặc quay video dự phòng.

---

## 6. Kịch bản demo T5 (kiểm đủ 5 chức năng)

- [ ] SV đăng ký đề tài
- [ ] GV duyệt đề tài
- [ ] SV nộp file theo mốc (thử một lần nộp trễ)
- [ ] GV nhận xét và chấm điểm
- [ ] Quản lý xem thống kê số SV đạt
- [ ] Mốc thời gian hiển thị đúng cho SV và GV

---

**Thay đổi chính khi style lại:**

- Đổi "bạn bạn" → "đồng đội" cho rõ ràng, tránh nhầm lẫn.
- Tách rõ 6 mục lớn: phân công → cắt phạm vi → kế hoạch cá nhân → handoff → checklist (chia theo người/ngày) → kịch bản demo.
- Checklist chia sub-heading theo mốc thời gian để dễ tick và dễ giao việc.
- Nhấn mạnh bằng **bold** các ý quan trọng (deadline, quy tắc DB, phần khó nhất…).
