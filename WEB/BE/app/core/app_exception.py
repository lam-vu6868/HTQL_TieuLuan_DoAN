"""Exception nghiệp vụ + đăng ký handler toàn cục."""

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from app.schemas.response import AppResponse


class AppException(Exception):
    """Exception dùng cho lỗi nghiệp vụ. Raise ở bất kỳ đâu trong app."""

    def __init__(self, status_code: int, error_code: str, message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message


def register_exception_handlers(app: FastAPI) -> None:
    """Gắn toàn bộ handler lỗi vào app. Gọi một lần trong main.py."""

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