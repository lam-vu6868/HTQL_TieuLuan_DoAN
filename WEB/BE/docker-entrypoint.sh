#!/bin/sh
set -e

echo "==> [BE] Chạy Alembic migration..."
alembic upgrade head

echo "==> [BE] Chạy seed dữ liệu mẫu (idempotent)..."
python seed.py

echo "==> [BE] Khởi động FastAPI (HTTP nội bộ Docker, không cần cert mkcert)..."
exec uvicorn main:app --host 0.0.0.0 --port 8000
