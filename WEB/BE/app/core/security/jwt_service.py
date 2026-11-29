from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError

from fastapi import Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.app_exception import AppException
from app.core.config import settings as BackendSetting
from app.core.database import get_db
from app.models import Account
from app.schemas.auth import TokenPayload

ALGORITHM = "HS256"


# ==========================================
# 1. TẠO JWT
# ==========================================
def create_jwt_token(
    account_id: int,
    email: str,
    expires_delta: Optional[timedelta] = None,
) -> str:
    now = datetime.now(timezone.utc)
    if expires_delta is None:
        expires_delta = timedelta(minutes=BackendSetting.ACCESS_EXPIRE_MINUTES)
    expire = datetime.now(timezone.utc) + expires_delta

    payload = {
        "sub": email,
        "data": account_id,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload=payload, key=BackendSetting.JWT_SECRET, algorithm=ALGORITHM)


# ==========================================
# 2. DEPENDENCY: LẤY ACCOUNT HIỆN TẠI
# ==========================================
# HTTPBearer: Swagger hiện ô paste token (không cần endpoint form-encoded).
# auto_error=False để mình tự raise AppException → response lỗi đồng bộ toàn hệ thống.
_bearer = HTTPBearer(auto_error=False)


async def get_current_account(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
) -> Account:
    """Giải mã Bearer token, trả về Account hiện tại. Raise AppException nếu lỗi."""

    # 1) Thiếu / sai header
    if credentials is None or not credentials.credentials:
        raise AppException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="MISSING_TOKEN",
            message="Chưa đăng nhập hoặc thiếu token!",
        )

    token = credentials.credentials  # đã tách sẵn "Bearer " ra

    # 2) Decode + validate payload
    try:
        payload = jwt.decode(
            jwt=token,
            key=BackendSetting.JWT_SECRET,
            algorithms=[ALGORITHM],
        )
        #  Lọc qua schemas, chỉ cần giữ lại sub và data ở đoạn này
        token_data = TokenPayload(**payload)
    except ExpiredSignatureError:
        raise AppException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="TOKEN_EXPIRED",
            message="Phiên đăng nhập đã kết thúc, vui lòng đăng nhập lại!",
        )
    except (InvalidTokenError, ValidationError):
        raise AppException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_TOKEN",
            message="Token không hợp lệ hoặc đã bị thay đổi!",
        )

    if token_data.data is None or token_data.sub is None:
        raise AppException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_TOKEN",
            message="Token không hợp lệ hoặc đã bị thay đổi!",
        )

    # 3) Truy vấn DB
    result = await db.execute(select(Account).where(Account.id == int(token_data.data)))
    account = result.scalars().first()

    if account is None:
        raise AppException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="ACCOUNT_NOT_FOUND",
            message="Tài khoản không tồn tại trong hệ thống!",
        )
    return account
