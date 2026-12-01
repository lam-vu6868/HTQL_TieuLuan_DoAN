"""Exception nghiệp vụ + đăng ký handler toàn cục.

Cây kế thừa:
    AppException
    ├── BadRequestError         (400)
    ├── UnauthorizedError       (401)
    ├── ForbiddenError          (403)
    ├── NotFoundError           (404)
    ├── ConflictError           (409)
    └── NotImplementedYetError  (501)

Handler toàn cục chỉ cần bắt AppException — đa hình lo phần còn lại.
"""

from enum import Enum

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.schemas.response import AppResponse


class AppException(Exception):
    """Lỗi nghiệp vụ gốc. Subclass khai báo status_code mặc định."""

    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"
    message: str = "Đã có lỗi xảy ra"

    def __init__(
        self,  message: str | None = None,*,
        error_code: str | Enum | None = None,
        status_code: int | None = None,
    ) -> None:
        if message is not None:
            self.message = message
        if error_code is not None:
            self.error_code = (
                error_code.value if isinstance(error_code, Enum) else error_code
            )
        if status_code is not None:
            self.status_code = status_code
        super().__init__(self.message)


def register_exception_handlers(app: FastAPI) -> None:
    """Gắn handler lỗi vào app. Gọi một lần trong main.py — không đổi."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content=jsonable_encoder(
                AppResponse(
                    success=False,
                    message=exc.message,
                    data=None,
                    error_code=exc.error_code,
                )
            ),
        )


class BadRequestError(AppException):
    status_code = 400


class UnauthorizedError(AppException):
    status_code = 401


class ForbiddenError(AppException):
    status_code = 403


class NotFoundError(AppException):
    status_code = 404


class ConflictError(AppException):
    status_code = 409


class NotImplementedYetError(AppException):
    status_code = 501


