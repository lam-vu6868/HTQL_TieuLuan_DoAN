<div align="center">

# HTTT07

### Hệ thống Quản lý Đề tài Tiểu luận và Đồ án tốt nghiệp

Ứng dụng hỗ trợ đăng ký đề tài, nộp báo cáo, nhận xét, chấm điểm và công bố kết quả.

![React](https://img.shields.io/badge/Frontend-React%2019-61DAFB?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL%2016-4169E1?logo=postgresql&logoColor=white)

</div>

---

## Giới thiệu

HTTT07 là đồ án môn **Ứng dụng hướng đối tượng**, xây dựng hệ thống quản lý Tiểu luận và Đồ án tốt nghiệp cho sinh viên ngành Công nghệ thông tin, Trường Đại học Bình Dương.

Hệ thống phục vụ **3 nhóm người dùng**:

| Vai trò        | Nghiệp vụ chính                                                             |
| -------------- | --------------------------------------------------------------------------- |
| **Sinh viên**  | Đăng ký đề tài cá nhân/nhóm, nộp báo cáo theo hạn, xem nhận xét và điểm     |
| **Giảng viên** | Duyệt/từ chối đề tài (kèm phản hồi), đặt mốc nộp Đồ án, nhận xét, chấm điểm |
| **Quản lý**    | Xem thống kê đạt/không đạt theo học phần, công bố điểm                      |

Hai quy trình nghiệp vụ được hỗ trợ:

1. **Tiểu luận** — theo lớp học phần. Sinh viên đăng ký cá nhân/nhóm, đề xuất tên + mô tả đề tài. Một hạn nộp chung cho cả lớp. Chấm điểm chung cho nhóm.
2. **Đồ án tốt nghiệp** — theo đợt + giảng viên hướng dẫn. GVHD đặt nhiều mốc nộp, mốc cuối chấm điểm.

Điểm chung: hồ sơ có trạng thái `DRAFT → PENDING → APPROVED / REJECTED`. Hồ sơ bị từ chối được sửa và gửi lại. Nộp trễ vẫn nhận (đánh dấu `is_late=true`).

---

## Công nghệ

| Phần     | Công nghệ                                                                                                                               |
| -------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Frontend | React 19, Vite, JavaScript (không TypeScript), Tailwind CSS 3.4, react-router 8, zustand 5, axios, @tanstack/react-query, framer-motion |
| Backend  | Python FastAPI (async), SQLAlchemy AsyncSession, Alembic, PostgreSQL 16                                                                 |
| Xác thực | JWT — access token trong RAM (zustand), refresh token trong cookie httpOnly                                                             |
| Dev      | HTTPS cục bộ bằng mkcert (FE `https://localhost:5173`, BE `https://localhost:8000`)                                                     |

**Lý do HTTPS khi dev:** cookie refresh token có `Secure` + `SameSite=Lax`, nên FE và BE phải cùng site và cùng HTTPS.

---

## Cấu trúc repository

```text
.
├── Docs/                  # Tài liệu nghiệp vụ, thiết kế, kế hoạch
├── WEB/
│   ├── BE/                # FastAPI, nghiệp vụ, migration, seed, test
│   ├── FE/                # Ứng dụng React
│   │   ├── FRONTEND_GUIDE.md    # ← Kiến trúc & quy ước FE (đọc trước khi code FE)
│   │   └── src/
│   ├── compose.yaml       # PostgreSQL cho dev
│   └── .gitignore
├── WEB(Cu)/               # Mã nguồn cũ (chỉ để tham khảo)
└── README.md
```

---

## Tình trạng hiện tại

### Backend — Đã hoàn thiện phần chính

- ✅ Xác thực JWT (login/refresh/logout)
- ✅ Đăng ký Tiểu luận (lớp, nhóm, hồ sơ đề tài)
- ✅ Đăng ký Đồ án (đợt, phân công GVHD)
- ✅ Duyệt/từ chối hồ sơ kèm feedback
- ✅ Mốc nộp, nộp file (local `BE/uploads/`), theo dõi nộp trễ
- ✅ Nhận xét, chấm điểm, công bố điểm
- ✅ Thống kê đạt/không đạt theo học phần
- ✅ Migration Alembic (15 bảng), seed data test

### Frontend — Đã xong nền, đang làm trang nghiệp vụ

- ✅ Đăng nhập, duy trì phiên, điều hướng theo vai trò
- ✅ Guard phân quyền (`RequireAuth`, `RequireRole`)
- ✅ Layout `AppShell` — sidebar (collapse/expand), responsive, dark mode toggle
- ✅ Bộ UI component dùng chung (Button, Input, Modal, DataTable, ... 15 component)
- ✅ Service pattern + react-query + toast
- ✅ Animation (framer-motion) cho modal, drawer, page transition
- ⏳ Trang nghiệp vụ (đang render `PlaceholderPage`, sẽ làm dần)

> Chi tiết FE: xem `Docs/10-frontend-guide.md`.

---

## Khởi chạy môi trường phát triển

### Yêu cầu

- Python 3.10+
- Node.js 20+ và npm
- Docker Desktop (hoặc Docker Engine + Docker Compose)
- **Chứng chỉ HTTPS local** cho FE và BE

Cần 2 file chứng chỉ `localhost+2.pem` và `localhost+2-key.pem`, đặt ở:

- `WEB/BE/cert/`
- `WEB/FE/cert/`

File chứng chỉ không quản lý trong Git. Dùng [mkcert](https://github.com/FiloSottile/mkcert) để tạo:

```bash
mkcert -install
mkcert -key-file localhost+2-key.pem -cert-file localhost+2.pem localhost 127.0.0.1 ::1
```

Sau đó copy 2 file vào cả 2 thư mục `cert/` ở trên.

### 1. Khởi chạy PostgreSQL

```powershell
$env:POSTGRES_PASSWORD = "<mat-khau-cuc-bo>"
docker compose -f WEB/compose.yaml up -d
```

PostgreSQL ánh xạ ra `localhost:5434`. **Không dùng mật khẩu dev cho production.**

### 2. Cấu hình và chạy Backend

Tạo `WEB/BE/.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://<user>:<password>@localhost:5434/httt07
FE_URL=https://localhost:5173
JWT_SECRET=<khoa-bi-mat-local>
```

Chạy:

```powershell
cd WEB/BE
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
alembic upgrade head
python seed.py              # nếu cần dữ liệu mẫu
.\run-be.bat
```

- Backend: `https://localhost:8000`
- Swagger UI: `https://localhost:8000/docs`
- OpenAPI: `https://localhost:8000/openapi.json`
- Có thể chạy lại `python seed.py` để đồng bộ lại dữ liệu mẫu sau khi test; tài khoản seed dùng mật khẩu `Password@123`.

### 3. Chạy Frontend

Tạo `WEB/FE/.env`:

```dotenv
VITE_API_URL=https://localhost:8000
```

Chạy:

```powershell
cd WEB/FE
npm ci
npm run dev
```

- Frontend: `https://localhost:5173`
- Nếu trình duyệt cảnh báo chứng chỉ → cài/đánh dấu tin cậy chứng chỉ (mkcert đã làm bước này).

### 4. Kiểm thử backend

```powershell
cd WEB/BE
.\tests\run_tests.bat
```

### 5. Tài khoản test

Xem `WEB/BE/app/seed/data.py` để lấy email và mật khẩu mẫu cho 3 role.

---

## Tài liệu

| File                                      | Nội dung                                                         |
| ----------------------------------------- | ---------------------------------------------------------------- |
| `PROJECT_CONTEXT.md`                      | Bối cảnh dự án, quy trình nghiệp vụ, phân chia công việc         |
| `FE_DESIGN.md`                            | Quy ước FE gốc (library, token, component, màu)                  |
| `WEB/FE/FRONTEND_GUIDE.md`                | **Kiến trúc & quy ước FE đã triển khai** (đọc trước khi code FE) |
| `Docs/01-phan-tich-nghiep-vu.md`          | Phân tích nghiệp vụ                                              |
| `Docs/02-so-do-uml.md`                    | Sơ đồ UML                                                        |
| `Docs/03-ke-hoach-trien-khai.md`          | Kế hoạch triển khai                                              |
| `Docs/06-thiet-ke-co-so-du-lieu.md`       | Thiết kế CSDL                                                    |
| `Docs/08-kich-ban-test-tieu-luan-be.md`   | Kịch bản test backend Tiểu luận                                  |
| `Docs/09-ke-hoach-trien-khai-m6-m5-m4.md` | Kế hoạch M4–M6                                                   |

---

## Quy trình làm việc nhóm

- **Git branch:** `main` (ổn định) ← `dev` (ghép) ← `feat/*` (ngắn hạn). Pull Request vào `dev`.
- **Không sửa file dùng chung** (`components/ui/*`, `constants/*`, `tailwind.config.js`, `index.css`) nếu không cần. Cần thì báo trước.
- **Phân chia FE:**
  - **Tuấn Anh:** nền tảng + đăng ký đề tài (SV), nhóm, nộp bài, duyệt (GV).
  - **Lâm Vũ:** chấm điểm, thống kê, đăng ký Đồ án.

---

## Kịch bản demo (5 chức năng bắt buộc)

1. **SV** đăng ký đề tài (tạo nhóm + gửi hồ sơ).
2. **GV** duyệt đề tài.
3. **SV** nộp file theo mốc (thử 1 lần nộp trễ).
4. **GV** nhận xét và chấm điểm.
5. **Quản lý** xem thống kê số SV đạt.
6. **Mốc thời gian** hiển thị đúng cho SV và GV.

---

## Thành viên

| MSSV     | Họ và tên           | Phần             |
| -------- | ------------------- | ---------------- |
| 23050102 | **Lý Lâm Vũ**       | BE chính, FE phụ |
| 23050118 | **Nguyễn Tuấn Anh** | FE chính, BE phụ |

---

_Dự án có tham khảo các công cụ AI trong quá trình phân tích, thiết kế và phát triển._
