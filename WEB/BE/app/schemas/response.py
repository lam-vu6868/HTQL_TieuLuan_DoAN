"""Khuôn response chung cho toàn bộ API."""

from typing import Generic, Optional, TypeVar
from pydantic import BaseModel

T = TypeVar("T")
class AppResponse(BaseModel, Generic[T]):
    """Bọc mọi response thành công lẫn lỗi để frontend dùng một interface duy nhất.

    - Thành công: success=True, data=<payload>, error_code=None
    - Lỗi:       success=False, data=None (hoặc chi tiết lỗi), error_code="..."
    """

    success: bool = True
    message: str = "Success"
    data: Optional[T] = None
    error_code: Optional[str] = None