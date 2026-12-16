<div align="center">

# 🎓 HTTT07 — Quản lý Đề tài Tiểu luận & Đồ án tốt nghiệp

## Tên đề tài: Xây dựng hệ thống hỗ trợ quản lý Tiểu Luận, Đồ Án cho sinh viên ngành CNTT trường Đại học Bình Dương sử dụng công nghệ ReactJS và FastAPI

**Đồ án môn Ứng dụng hướng đối tượng** · Trường Đại học Bình Dương

![React](https://img.shields.io/badge/FE-React%2019%20%2B%20Vite-61DAFB?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/BE-FastAPI%20Async-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/DB-PostgreSQL%2016-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-89%2F89%20PASS-3fb950?logo=checkmarx&logoColor=white)

</div>

---

## 👥 Thành viên

|   MSSV   | Họ và tên           | Phần demo                 |
| :------: | ------------------- | ------------------------- |
| 23050118 | **Nguyễn Tuấn Anh** | 🟦 Luồng Tiểu luận        |
| 23050102 | **Lý Lâm Vũ**       | 🟩 Luồng Đồ án tốt nghiệp |

---

## 📖 Giới thiệu

> Hệ thống hỗ trợ **đăng ký đề tài**, **nộp báo cáo**, **nhận xét**, **chấm điểm** và **công bố kết quả** cho sinh viên ngành Công nghệ thông tin — với **3 vai trò**: 🎓 Sinh viên · 👨‍🏫 Giảng viên · 🛡️ Quản lý.

---

## 🔄 Luồng nghiệp vụ tổng quan

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontSize':'18px','fontFamily':'Segoe UI, Inter, sans-serif'},'flowchart':{'nodeSpacing':40,'rankSpacing':55,'curve':'basis'}}}%%
flowchart TB
    subgraph R1[" "]
        direction LR
        A["① SV Đăng ký đề tài"] --> B{"② GV Duyệt"}
    end
    subgraph R2[" "]
        direction LR
        C["③ Mốc & Nộp bài"] --> D["④ Nhận xét & Chấm điểm"]
    end
    subgraph R3[" "]
        direction LR
        E["⑤ Công bố & Thống kê"]
    end
    B -- "✅ Duyệt" --> C
    B -. "❌ Từ chối (kèm lý do)" .-> A
    D --> E
    style R1 fill:transparent,stroke:transparent
    style R2 fill:transparent,stroke:transparent
    style R3 fill:transparent,stroke:transparent
```

**Phân loại hình thức**

| Loại                                   | Đặc điểm                                                                               |
| :------------------------------------- | :------------------------------------------------------------------------------------- |
| 📝 **Tiểu luận** _(theo lớp học phần)_ | Cá nhân **hoặc nhóm** · 1 hạn nộp chung · hỗ trợ **chấm chung** & **chấm riêng**       |
| 🎯 **Đồ án tốt nghiệp** _(theo đợt)_   | Cá nhân · SV tự chọn GVHD · duyệt tự tạo phân công · **nhiều mốc nộp** (1 mốc cuối kỳ) |

> 🔁 **Trạng thái hồ sơ:** `DRAFT → PENDING → APPROVED / REJECTED`
> Hồ sơ bị từ chối được sửa & gửi lại. Nộp trễ vẫn nhận (đánh dấu `is_late=true`).

---

## ✅ 5 chức năng bắt buộc đã hoàn thiện

|   #   | Chức năng                     | Mô tả ngắn                                                                                     |
| :---: | :---------------------------- | :--------------------------------------------------------------------------------------------- |
| **1** | 📝 **Đăng ký & Duyệt đề tài** | SV đề xuất (sửa & gửi lại nếu bị từ chối) · GV duyệt/từ chối kèm lý do                         |
| **2** | 📤 **Nộp báo cáo định kỳ**    | Upload/thay/tải file · tự đánh dấu nộp trễ (`is_late`) · khóa nộp khi đã chấm điểm             |
| **3** | 🗓️ **Quản lý mốc thời gian**  | GVHD đặt nhiều mốc Đồ án (tối đa 1 mốc cuối) · hiển thị trạng thái quá hạn/đã nộp              |
| **4** | ✍️ **Nhận xét & Chấm điểm**   | GV ghi nhận xét · nhập điểm (chung/riêng) · chỉnh ngưỡng đạt trước khi công bố                 |
| **5** | 📊 **Công bố & Thống kê**     | Quản lý duyệt công bố (SV chỉ xem điểm sau công bố) · thống kê **Đạt / Không đạt / Chưa chấm** |

---

## 🏗️ Kiến trúc & Kiểm thử

- **Công nghệ:** React 19 + Vite · FastAPI (async) + SQLAlchemy AsyncSession · PostgreSQL 16
- **Kiến trúc OOP phân lớp:** `React FE` ↔ `FastAPI (Router → Schema → Service → Repository → Model)` ↔ `PostgreSQL (15 bảng)`
- **Bảo mật:** JWT Access Token (RAM) + Refresh Token `HttpOnly Cookie` (Rotation) + phân quyền 3 vai trò
- **Kiểm thử tự động:** ✅ **89/89 ca test PASS** (`WEB\BE\tests\run_tests.bat`)

---

## 🚀 Chạy nhanh bằng Docker

```powershell
cd WEB
docker compose up -d --build
```

| Dịch vụ        | Địa chỉ                      |
| :------------- | :--------------------------- |
| 🌐 **Web**     | `http://localhost:5173`      |
| 📚 **Swagger** | `http://localhost:8000/docs` |

### 🔑 Tài khoản mẫu _(mật khẩu: `Password@123`)_

| Vai trò       | Tài khoản                                             |
| ------------- | ----------------------------------------------------- |
| 🛡️ Quản lý    | `admin@bdu.edu.vn`                                    |
| 👨‍🏫 Giảng viên | `gv01@bdu.edu.vn` · `gv02@bdu.edu.vn`                 |
| 🎓 Sinh viên  | `sv03@student.bdu.edu.vn` · `sv06@student.bdu.edu.vn` |

### 📚 Kịch bản demo

- 🟦 [Tiểu luận](Docs/13-kich-ban-demo-luong-tieu-luan.md)
- 🟩 [Đồ án](Docs/12-kich-ban-demo-luong-do-an.md)
- 🐳 [Hướng dẫn Docker](Docs/11-huong-dan-docker.md)

---

## 📎 Phụ lục tham khảo

### 🧰 Công nghệ chi tiết

| Phần         | Công nghệ                                                                                                                               |
| :----------- | :-------------------------------------------------------------------------------------------------------------------------------------- |
| **Frontend** | React 19, Vite, JavaScript (không TypeScript), Tailwind CSS 3.4, react-router 8, zustand 5, axios, @tanstack/react-query, framer-motion |
| **Backend**  | Python FastAPI (async), SQLAlchemy AsyncSession, Alembic, PostgreSQL 16                                                                 |
| **Xác thực** | JWT — access token trong RAM (zustand), refresh token trong cookie httpOnly                                                             |
| **Dev**      | HTTPS cục bộ bằng mkcert (FE `https://localhost:5173`, BE `https://localhost:8000`)                                                     |

> 🔒 **Lý do HTTPS khi dev:** cookie refresh token có `Secure` + `SameSite=Lax`, nên FE và BE phải cùng site và cùng HTTPS.

### 🗂️ Cấu trúc repository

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

<div align="center">

_Dự án có tham khảo các công cụ AI trong quá trình phân tích, thiết kế và phát triển._

</div>
