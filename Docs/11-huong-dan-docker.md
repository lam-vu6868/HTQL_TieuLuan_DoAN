# Hướng dẫn đóng gói & chạy toàn bộ hệ thống bằng Docker (`WEB/`)

Docker Compose đã được cấu hình trọn gói cho cả 3 dịch vụ: **PostgreSQL (`postgres`) + FastAPI (`be`) + React/Nginx (`fe`)**.

---

## 1. Vì sao chạy Docker KHÔNG cần `cert` (`mkcert`) và KHÔNG bị lỗi?

- Khi dev trực tiếp trên máy local (`run-be.bat` + `npm run dev`), bạn dùng `mkcert` (`cert/localhost+2.pem`) để bật HTTPS.
- Khi đóng gói Docker:
  - Các file `cert/*.pem` **không được đưa vào image** (đã loại trong `.dockerignore`) vì chứng chỉ `mkcert` chỉ có giá trị trên máy tạo ra nó — đưa sang máy khác sẽ gây lỗi trình duyệt hoặc lỗi build.
  - Bên trong Docker, **BE chạy HTTP thuần (`uvicorn main:app --host 0.0.0.0 --port 8000`)** với `COOKIE_SECURE=False`, **FE chạy Nginx trên `http://localhost:5173`** gọi `http://localhost:8000`.
  - Vì cả hai đều nằm trên `localhost` (same-site), **CORS và Cookie `refresh_token` (`HttpOnly`, `SameSite=Lax`) hoạt động hoàn toàn bình thường mà không cần `mkcert`**.
  - File `WEB/FE/vite.config.js` cũng đã được kiểm tra `fs.existsSync(...)` nên build trong Docker không lỗi thiếu file `cert/`, còn dev local có `cert/` vẫn chạy HTTPS bình thường.

---

## 2. Cách chạy trọn gói (1 lệnh duy nhất)

> **Lưu ý:** Nếu bạn đang mở server local `run-be.bat` (port `8000`) hoặc `npm run dev` (port `5173`), hãy tắt chúng trước để không bị trùng cổng.

Mở terminal tại thư mục `WEB`:
```powershell
cd d:\HTQL_TieuLuan_DoAN\WEB
docker compose up -d --build
```

Khi container `be` khởi động, [docker-entrypoint.sh](../WEB/BE/docker-entrypoint.sh) sẽ **tự động**:
1. Chờ `postgres` sẵn sàng (`service_healthy`).
2. Chạy `alembic upgrade head` để tạo bảng.
3. Chạy `python seed.py` để nạp dữ liệu mẫu (chạy lại nhiều lần không bị trùng).
4. Khởi động FastAPI tại cổng `8000`.

### Truy cập hệ thống
- **Frontend (Web App)**: `http://localhost:5173`
- **Backend Swagger UI**: `http://localhost:8000/docs`
- **Health check**: `http://localhost:8000/health`

Tài khoản mẫu (mật khẩu chung `Password@123`):
- Quản lý: `admin@bdu.edu.vn`
- Giảng viên: `gv01@bdu.edu.vn`, `gv02@bdu.edu.vn`, `gv03@bdu.edu.vn`
- Sinh viên: `sv01@student.bdu.edu.vn` .. `sv12@student.bdu.edu.vn`

---

## 3. Các lệnh thường dùng

```powershell
# Xem trạng thái 3 container
docker compose ps

# Xem log BE / FE
docker compose logs -f be
docker compose logs -f fe

# Dừng hệ thống (giữ nguyên dữ liệu DB và file upload)
docker compose down

# Dừng và xóa sạch DB + file upload để seed lại từ đầu
docker compose down -v
docker compose up -d --build
```
