"""Nghiệp vụ xác thực: đăng nhập, làm mới token, đăng xuất."""

from datetime import datetime, timedelta, timezone

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.app_exception import AppException
from app.core.config import settings
from app.core.security.jwt_service import create_jwt_token
from app.core.security.password import verify_password
from app.core.security.refresh_token import generate_refresh_token, hash_refresh_token
from app.models import Account, Lecturer, RefreshToken, Role, Student
from app.schemas.auth import AccountOut, AuthData


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------- login ----------
    async def login(self, email: str, password: str) -> tuple[AuthData, str]:
        """Trả (AuthData, refresh_token_raw)."""
        result = await self.db.execute(select(Account).where(Account.email == email))
        account = result.scalars().first()

        # Cùng một thông báo cho "sai email" và "sai mật khẩu" để không lộ email nào tồn tại
        if account is None or not verify_password(password, account.password_hash):
            raise AppException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="INVALID_CREDENTIALS",
                message="Email hoặc mật khẩu không đúng!",
            )
        return await self._issue(account)

    # ---------- refresh (rotation) ----------
    async def refresh(self, raw_token: str | None) -> tuple[AuthData, str]:
        """Đổi refresh token cũ lấy cặp mới; token cũ bị thu hồi ngay."""
        token = await self._find_token(raw_token)
        now = datetime.now(timezone.utc)

        if token is None or token.revoked or token.expires_at <= now:
            raise AppException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="INVALID_REFRESH_TOKEN",
                message="Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại!",
            )

        account = await self.db.get(Account, token.account_id)
        if account is None:
            raise AppException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="ACCOUNT_NOT_FOUND",
                message="Tài khoản không tồn tại trong hệ thống!",
            )

        token.revoked = True  # commit chung với token mới trong _issue
        return await self._issue(account)

    # ---------- logout ----------
    async def logout(self, raw_token: str | None) -> None:
        """Idempotent: không có token / token lạ vẫn coi là đăng xuất thành công."""
        token = await self._find_token(raw_token)
        if token is not None and not token.revoked:
            token.revoked = True
            await self.db.commit()

    # ---------- lấy thông tin account kèm full_name ----------
    async def get_account_out(self, account: Account) -> AccountOut:
        """Trả AccountOut kèm full_name tra từ bảng students / lecturers (Quản lý dùng tên mặc định)."""
        full_name: str | None = None
        if account.role == Role.STUDENT:
            full_name = await self.db.scalar(
                select(Student.full_name).where(Student.account_id == account.id)
            )
        elif account.role == Role.LECTURER:
            full_name = await self.db.scalar(
                select(Lecturer.full_name).where(Lecturer.account_id == account.id)
            )
        elif account.role == Role.MANAGER:
            full_name = "Quản lý đào tạo"

        return AccountOut(
            id=account.id,
            email=account.email,
            role=account.role,
            full_name=full_name,
        )

    # ---------- nội bộ ----------
    async def _find_token(self, raw_token: str | None) -> RefreshToken | None:
        if not raw_token:
            return None
        result = await self.db.execute(
            select(RefreshToken).where(RefreshToken.token_hash == hash_refresh_token(raw_token))
        )
        return result.scalars().first()

    async def _issue(self, account: Account) -> tuple[AuthData, str]:
        # Dựng AuthData TRƯỚC khi commit: sau commit các thuộc tính ORM có thể bị expire,
        # đọc lại trong async sẽ lỗi MissingGreenlet.
        access_token = create_jwt_token(account_id=account.id, email=account.email)
        account_out = await self.get_account_out(account)
        auth_data = AuthData(
            access_token=access_token,
            expires_in=settings.ACCESS_EXPIRE_MINUTES * 60,
            account=account_out,
        )

        raw_refresh = generate_refresh_token()
        self.db.add(
            RefreshToken(
                account_id=account.id,
                token_hash=hash_refresh_token(raw_refresh),
                expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_EXPIRE_DAYS),
            )
        )
        await self.db.commit()
        return auth_data, raw_refresh

    