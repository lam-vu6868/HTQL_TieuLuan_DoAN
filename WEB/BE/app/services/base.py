"""Lớp cơ sở cho các Service — gom phần dùng chung."""

from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.app_exception import ConflictError
from app.core.error_code import ErrorCode


class BaseService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _commit(
        self,
        *objs,
        conflict_code: ErrorCode | str = ErrorCode.CONFLICT,
    ) -> None:
        """Flush + commit. Đổi IntegrityError thành ConflictError 409.

        - flush: đẩy INSERT/UPDATE xuống DB ngay để bắt vi phạm unique index
          (đua giữa hai request) trước khi commit.
        - conflict_code: cho phép Service override mã lỗi nghiệp vụ
          (vd. RegistrationService dùng ALREADY_REGISTERED).
        - refresh các obj sau commit để tránh MissingGreenlet khi router đọc.
        """
        try:
            await self.db.flush()
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            raise ConflictError(
                "Dữ liệu vừa được thay đổi bởi thao tác khác, hãy tải lại và thử lại",
                error_code=conflict_code,
            )
        for obj in objs:
            await self.db.refresh(obj)

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)