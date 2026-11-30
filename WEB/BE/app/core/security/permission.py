from fastapi import Depends, status

from app.core.app_exception import AppException
from app.core.security.jwt_service import get_current_account
from app.models import Account
from app.models.enums import Role


def require_role(*allowed_roles: Role):
    """Dependency kiểm tra vai trò.

    Dùng:  account: Account = Depends(require_role(Role.MANAGER, Role.LECTURER))
    """

    async def _checker(account: Account = Depends(get_current_account)) -> Account:
        if account.role not in allowed_roles:
            raise AppException(
                status_code=status.HTTP_403_FORBIDDEN,
                error_code="FORBIDDEN",
                message="Bạn không có quyền thực hiện thao tác này!",
            )
        return account

    return _checker