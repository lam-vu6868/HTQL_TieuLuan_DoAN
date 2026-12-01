"""Lưu / xóa / mở file upload trên đĩa. Không biết gì về nghiệp vụ."""

from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool

from app.core import app_exception as ExceptionService
from app.core.config import settings
from app.core.error_code import ErrorCode

_CHUNK = 1024 * 1024  # đọc 1MB mỗi lần


class FileStorage:
    def __init__(self) -> None:
        self.root = settings.upload_root

    async def save(self, registration_id: int, file: UploadFile) -> str:
        """Kiểm tra rồi ghi file, trả về đường dẫn TƯƠNG ĐỐI để lưu vào DB."""
        ext = Path(file.filename or "").suffix.lower().lstrip(".")
        if ext not in settings.allowed_exts:
            raise ExceptionService.BadRequestError(
                f"Chỉ chấp nhận: {', '.join(sorted(settings.allowed_exts))}",
                error_code=ErrorCode.FILE_TYPE_NOT_ALLOWED,
            )

        max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
        data = bytearray()
        while chunk := await file.read(_CHUNK):
            data.extend(chunk)
            if len(data) > max_bytes:  # dừng sớm, không đọc hết file quá lớn
                raise ExceptionService.BadRequestError(
                    f"File vượt quá {settings.MAX_UPLOAD_MB}MB",
                    error_code=ErrorCode.FILE_TOO_LARGE,
                    status_code=413,
                )
        if not data:
            raise ExceptionService.BadRequestError("File rỗng", error_code=ErrorCode.FILE_EMPTY)

        rel = f"{registration_id}/{uuid4().hex}.{ext}"
        await run_in_threadpool(self._write, self.root / rel, bytes(data))
        return rel

    @staticmethod
    def _write(path: Path, data: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    async def delete(self, rel_path: str) -> None:
        try:
            await run_in_threadpool(self._resolve(rel_path).unlink, True)
        except OSError:
            pass  # xóa file rác thất bại không được làm hỏng request

    def open_path(self, rel_path: str) -> Path:
        path = self._resolve(rel_path)
        if not path.is_file():
            raise ExceptionService.NotFoundError("Không tìm thấy file trên máy chủ",
                                error_code=ErrorCode.FILE_NOT_FOUND)
        return path

    def _resolve(self, rel_path: str) -> Path:
        path = (self.root / rel_path).resolve()
        if self.root.resolve() not in path.parents:  # chặn path traversal
            raise ExceptionService.NotFoundError("Đường dẫn file không hợp lệ",
                                error_code=ErrorCode.FILE_NOT_FOUND)
        return path